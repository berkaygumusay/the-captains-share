export class ApiError extends Error {
  constructor(code, message, status) {
    super(message);
    this.name = "ApiError";
    this.code = code;
    this.status = status;
  }
}

let sessionCapability = null;
let sessionExpiresAt = 0;

async function request(path, options = {}) {
  const controller = new AbortController();
  const timeout = window.setTimeout(() => controller.abort(), options.timeout || 15000);
  try {
    const response = await fetch(path, { ...options, signal: controller.signal, headers: { ...(options.headers || {}), Accept: "application/json" } });
    const payload = await response.json();
    if (!response.ok || !payload.ok) {
      const error = payload.error || { code: "REQUEST_FAILED", message: "The audit request failed." };
      throw new ApiError(error.code, error.message, response.status);
    }
    return payload.data;
  } catch (error) {
    if (error.name === "AbortError") throw new ApiError("REQUEST_TIMED_OUT", "The audit request timed out.", 0);
    if (error instanceof TypeError) throw new ApiError("NETWORK_ERROR", "The local audit server could not be reached.", 0);
    throw error;
  } finally {
    window.clearTimeout(timeout);
  }
}

async function getSessionCapability() {
  if (sessionCapability && Date.now() + 5000 < sessionExpiresAt) return sessionCapability;
  const session = await request("/api/session");
  sessionCapability = session.capability;
  sessionExpiresAt = Date.parse(session.expires_at);
  return sessionCapability;
}

export const api = {
  get(path, options) { return request(path, options); },
  async command(path, body, options = {}) {
    return this.post(path, body, options);
  },
  async post(path, body, options = {}) {
    const capability = await getSessionCapability();
    try {
      return await request(path, {
        ...options,
        method: "POST",
        headers: {
          ...(options.headers || {}),
          "Content-Type": "application/json",
          "X-Project-Session": capability,
        },
        body: JSON.stringify(body),
      });
    } catch (error) {
      if (error.code !== "SESSION_CAPABILITY_EXPIRED" && error.code !== "SESSION_CAPABILITY_INVALID") throw error;
      sessionCapability = null;
      sessionExpiresAt = 0;
      const refreshed = await getSessionCapability();
      return request(path, {
        ...options,
        method: "POST",
        headers: {
          ...(options.headers || {}),
          "Content-Type": "application/json",
          "X-Project-Session": refreshed,
        },
        body: JSON.stringify(body),
      });
    }
  },
  async pollAction(runId, onUpdate) {
    for (;;) {
      const record = await request(`/api/actions/${encodeURIComponent(runId)}`);
      onUpdate(record);
      if (record.state !== "running") return record;
      await new Promise((resolve) => window.setTimeout(resolve, 500));
    }
  },
};
