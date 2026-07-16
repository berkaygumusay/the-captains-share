export class ApiError extends Error {
  constructor(code, message, status) {
    super(message);
    this.name = "ApiError";
    this.code = code;
    this.status = status;
  }
}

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
    throw error;
  } finally {
    window.clearTimeout(timeout);
  }
}

export const api = {
  get(path, options) { return request(path, options); },
  post(path, body, options) {
    return request(path, { ...options, method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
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
