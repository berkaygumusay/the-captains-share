import { element, list, valueOrUnknown } from "./dom.js";

const KIND_ORDER = [
  "work",
  "decisions",
  "scope",
  "research",
  "risks",
  "actions",
  "meeting-notes",
  "fixtures",
  "file",
  "test",
  "evidence",
];

const KIND_LABELS = {
  work: "İş paketleri",
  decisions: "Kararlar",
  scope: "Kapsam kuralları",
  research: "Araştırma",
  risks: "Riskler",
  actions: "Aksiyonlar",
  "meeting-notes": "Toplantı notları",
  fixtures: "Fixture'lar",
  file: "Dosyalar",
  test: "Testler",
  evidence: "Kanıtlar",
};

const RELATION_LABELS = {
  depends_on: "bağımlı",
  authorized_by: "yetkilendiren",
  implemented_in: "uygulandığı yer",
  verified_by: "doğrulayan",
  evidenced_by: "kanıtlayan",
  documented_in: "belgelendiği yer",
  sourced_from: "kaynak alınan",
};

const CONTEXT_NODE_LIMIT = 25;
const CONTEXT_EDGE_LIMIT = 40;

function kindLabel(kind) {
  return KIND_LABELS[kind] || valueOrUnknown(kind);
}

function relationLabel(type) {
  return RELATION_LABELS[type] || valueOrUnknown(type).replaceAll("_", " ");
}

function nodeIndex(graph) {
  return new Map(list(graph?.nodes).map((node) => [node.id, node]));
}

export function connectedEdges(graph, nodeId) {
  return list(graph?.edges)
    .filter((edge) => edge.source === nodeId || edge.target === nodeId)
    .map((edge) => ({
      ...edge,
      direction: edge.source === nodeId ? "outgoing" : "incoming",
      other_node_id: edge.source === nodeId ? edge.target : edge.source,
    }));
}

export function connectedNodeIds(graph, nodeId) {
  return new Set([nodeId, ...connectedEdges(graph, nodeId).map((edge) => edge.other_node_id)]);
}

function contextFor(graph, nodeId) {
  const nodes = nodeIndex(graph);
  const selected = nodes.get(nodeId) || null;
  const relationships = connectedEdges(graph, nodeId).slice(0, CONTEXT_EDGE_LIMIT);
  const connectedIds = [...new Set(relationships.map((edge) => edge.other_node_id))];
  const connectedNodes = connectedIds
    .slice(0, CONTEXT_NODE_LIMIT)
    .map((id) => nodes.get(id))
    .filter(Boolean);
  return {
    snapshot_id: graph?.snapshot_id || null,
    selected_node: selected,
    connected_nodes: connectedNodes,
    relationships,
    warnings: list(graph?.warnings).slice(0, 20),
    source_truncation: graph?.truncation || { nodes: 0, edges: 0 },
    bounded: {
      node_limit: CONTEXT_NODE_LIMIT,
      edge_limit: CONTEXT_EDGE_LIMIT,
      nodes_omitted: Math.max(0, connectedIds.length - connectedNodes.length),
      edges_omitted: Math.max(0, connectedEdges(graph, nodeId).length - relationships.length),
    },
  };
}

export async function copyCodexContext(graph, nodeId, actions = {}) {
  const context = contextFor(graph, nodeId);
  const payload = JSON.stringify(context, null, 2);
  try {
    await navigator.clipboard.writeText(payload);
    actions.announce?.("Codex bağlamı kopyalandı.");
    return context;
  } catch (error) {
    actions.announce?.("Codex bağlamı kopyalanamadı.", true);
    throw error;
  }
}

function renderRelationshipGroup(title, relationships, graph, actions) {
  const section = element("section", "relationship-group");
  section.append(element("h3", "", title));
  if (!relationships.length) {
    section.append(element("p", "map-empty", "Bu yönde kayıtlı ilişki yok."));
    return section;
  }
  const nodes = nodeIndex(graph);
  const listNode = element("ul", "relationship-list");
  relationships.forEach((relationship) => {
    const other = nodes.get(relationship.other_node_id);
    const item = element("li");
    const button = element("button", "relationship-button");
    button.type = "button";
    button.dataset.nodeId = relationship.other_node_id;
    button.append(
      element("span", "relationship-type", relationLabel(relationship.type)),
      element("strong", "", other?.label || relationship.other_node_id),
      element("span", "relationship-kind", kindLabel(other?.kind || "kayıt")),
    );
    button.addEventListener("click", () => actions.selectNode(relationship.other_node_id));
    item.append(button);
    listNode.append(item);
  });
  section.append(listNode);
  return section;
}

export function renderNodeInspector(graph, selectedNodeId, actions = {}) {
  const inspector = element("aside", "map-node-inspector");
  inspector.setAttribute("aria-label", "Seçili harita kaydı");
  const nodes = nodeIndex(graph);
  const node = nodes.get(selectedNodeId);
  if (!node) {
    inspector.append(
      element("p", "map-inspector-kicker", "Kanıt müfettişi"),
      element("h2", "", "Bir kayıt seç"),
      element("p", "map-empty", "Kaynağı ve etkilediği kayıtları görmek için bir harita düğümü seç."),
    );
    return inspector;
  }

  const relationships = connectedEdges(graph, node.id);
  const outgoing = relationships.filter((edge) => edge.direction === "outgoing");
  const incoming = relationships.filter((edge) => edge.direction === "incoming");
  inspector.dataset.selectedNodeId = node.id;
  const title = element("h2", "map-inspector-title", node.label);
  title.tabIndex = -1;
  inspector.append(
    element("p", "map-inspector-kicker", kindLabel(node.kind)),
    title,
    element("p", "map-node-id", node.id),
  );

  const facts = element("dl", "map-facts");
  [
    ["Durum", node.state],
    ["Yetkili kaynak", node.source],
    ["Doğrudan ilişki", relationships.length],
  ].forEach(([label, value]) => {
    facts.append(element("dt", "", label), element("dd", "", valueOrUnknown(value)));
  });
  inspector.append(facts);

  const actionsRow = element("div", "map-inspector-actions");
  const source = element("button", "quiet-button", "Kaynağı incele");
  source.type = "button";
  source.addEventListener("click", () => actions.openSource?.(node, source));
  const copy = element("button", "primary-button", "Codex bağlamını kopyala");
  copy.type = "button";
  copy.addEventListener("click", () => copyCodexContext(graph, node.id, actions));
  actionsRow.append(source, copy);
  const workTransitions = { planned: ["in_progress", "blocked"], in_progress: ["blocked", "complete"], blocked: ["in_progress"], complete: [] };
  if (node.kind === "work" && (workTransitions[node.state] || []).length) {
    const resourceId = node.id.startsWith("work:") ? node.id.slice("work:".length) : node.id;
    const edit = element("button", "quiet-button", "Hızlı düzenle");
    edit.type = "button";
    edit.dataset.editorKind = "work";
    edit.dataset.editorId = resourceId;
    edit.addEventListener("click", () => actions.openQuickEditor?.("work", resourceId, edit));
    actionsRow.append(edit);
  } else if (node.kind === "work") {
    actionsRow.append(element("p", "unsupported-edit", "Bu iş salt okunurdur; güncel durumdan izin verilen bir sonraki geçiş yok."));
  } else if (node.kind === "decisions") {
    const resourceId = node.id.startsWith("decisions:") ? node.id.slice("decisions:".length) : node.id;
    const successor = element("button", "quiet-button", "Ardıl karar oluştur");
    successor.type = "button";
    successor.dataset.editorKind = "decisions";
    successor.dataset.editorId = resourceId;
    successor.addEventListener("click", () => actions.openFullEditor?.("decisions", resourceId, successor));
    actionsRow.append(successor);
  } else {
    const explanation = element("p", "unsupported-edit", "Düzenleme bu sürümde kapalı; bu kayıt haritada salt okunurdur.");
    explanation.id = `unsupported-map-${String(node.id).replace(/[^A-Za-z0-9_-]/g, "-")}`;
    actionsRow.append(explanation);
  }
  inspector.append(
    actionsRow,
    renderRelationshipGroup("Giden ilişkiler", outgoing, graph, actions),
    renderRelationshipGroup("Gelen ilişkiler", incoming, graph, actions),
  );
  return inspector;
}

function renderLane(kind, nodes, selectedNodeId, actions) {
  const lane = element("section", `map-lane map-lane-${kind}`);
  lane.dataset.kind = kind;
  const heading = element("div", "map-lane-heading");
  heading.append(element("h2", "", kindLabel(kind)), element("span", "", `${nodes.length} kayıt`));
  lane.append(heading);
  const nodeList = element("div", "map-node-list");
  nodes.forEach((node) => {
    const button = element("button", `map-node map-node-${node.kind}`);
    button.type = "button";
    button.dataset.nodeId = node.id;
    button.setAttribute("aria-pressed", node.id === selectedNodeId ? "true" : "false");
    button.append(
      element("strong", "", node.label),
      element("span", "map-node-state", valueOrUnknown(node.state)),
      element("span", "map-node-id", node.id),
    );
    button.addEventListener("click", () => actions.selectNode(node.id));
    nodeList.append(button);
  });
  lane.append(nodeList);
  return lane;
}

function orderedKinds(groups) {
  return [...groups.keys()].sort((left, right) => {
    const leftIndex = KIND_ORDER.indexOf(left);
    const rightIndex = KIND_ORDER.indexOf(right);
    if (leftIndex === -1 && rightIndex === -1) return left.localeCompare(right, "tr");
    if (leftIndex === -1) return 1;
    if (rightIndex === -1) return -1;
    return leftIndex - rightIndex;
  });
}

function defaultSelectedNode(graph, nodes) {
  const degree = new Map(nodes.map((node) => [node.id, connectedEdges(graph, node.id).length]));
  return [...nodes].sort((left, right) => {
    const byDegree = degree.get(right.id) - degree.get(left.id);
    if (byDegree) return byDegree;
    const leftKind = KIND_ORDER.indexOf(left.kind);
    const rightKind = KIND_ORDER.indexOf(right.kind);
    const byKind = (leftKind === -1 ? KIND_ORDER.length : leftKind) - (rightKind === -1 ? KIND_ORDER.length : rightKind);
    return byKind || left.id.localeCompare(right.id, "tr");
  })[0]?.id;
}

export function selectNode(root, stateOrGraph, nodeId, actions = {}) {
  const state = stateOrGraph?.is_map_state
    ? stateOrGraph
    : {
        is_map_state: true,
        graph: stateOrGraph,
        selectedNodeId: stateOrGraph?.selected_node_id,
        focusNodeId: stateOrGraph?.focus_node_id,
        viewMode: stateOrGraph?.view_mode === "all" ? "all" : "connected",
      };
  if (!nodeIndex(state.graph).has(nodeId)) return state.graph;
  state.selectedNodeId = nodeId;
  state.graph = { ...state.graph, selected_node_id: nodeId };
  const selected = [...root.querySelectorAll(".map-node")].find((node) => {
    const active = node.dataset.nodeId === nodeId;
    node.setAttribute("aria-pressed", active ? "true" : "false");
    return active;
  });
  const scopedActions = {
    ...actions,
    selectNode: (nextNodeId) => selectNode(root, state, nextNodeId, actions),
  };
  const inspector = renderNodeInspector(state.graph, nodeId, scopedActions);
  root.querySelector(".map-node-inspector")?.replaceWith(inspector);
  if (selected) selected.focus({ preventScroll: true });
  else inspector.querySelector(".map-inspector-title")?.focus({ preventScroll: true });
  actions.onSelect?.(nodeId);
  return state.graph;
}

export function renderProjectMap(root, graph, actions = {}) {
  const nodes = list(graph?.nodes);
  const selectedNodeId = nodes.some((node) => node.id === graph?.selected_node_id)
    ? graph.selected_node_id
    : defaultSelectedNode(graph, nodes);
  const viewMode = graph?.view_mode === "all" ? "all" : "connected";
  const focusNodeId = nodes.some((node) => node.id === graph?.focus_node_id)
    ? graph.focus_node_id
    : selectedNodeId;
  const state = {
    is_map_state: true,
    graph: { ...graph, selected_node_id: selectedNodeId, focus_node_id: focusNodeId, view_mode: viewMode },
    selectedNodeId,
    focusNodeId,
    viewMode,
  };
  const focusedIds = connectedNodeIds(state.graph, focusNodeId);
  const visibleNodes = viewMode === "all" ? nodes : nodes.filter((node) => focusedIds.has(node.id));
  const scopedActions = {
    ...actions,
    selectNode: (nodeId) => selectNode(root, state, nodeId, actions),
  };

  const shell = element("section", "project-map page-enter");
  const intro = element("header", "map-intro");
  const introCopy = element("div");
  introCopy.append(
    element("p", "eyebrow", "Plan → otorite → kanıt"),
    element("h2", "", "Proje topolojisi"),
    element("p", "", "Bir kaydı seç; yetkili kaynağını, gelen etkileri ve doğrulama yolunu aynı bağlamda izle."),
  );
  const introTools = element("div", "map-intro-tools");
  introTools.append(element("p", "map-counts", `${visibleNodes.length}/${nodes.length} düğüm · ${list(graph?.edges).length} ilişki`));
  const modes = element("div", "map-modes");
  modes.setAttribute("role", "group");
  modes.setAttribute("aria-label", "Harita kapsamı");
  [["connected", "Odak çevresi"], ["all", "Tüm kayıtlar"]].forEach(([mode, label]) => {
    const button = element("button", "map-mode-button", label);
    button.type = "button";
    button.dataset.mode = mode;
    button.setAttribute("aria-pressed", mode === viewMode ? "true" : "false");
    button.addEventListener("click", () => {
      state.viewMode = mode;
      state.focusNodeId = state.selectedNodeId;
      state.graph = { ...state.graph, selected_node_id: state.selectedNodeId, focus_node_id: state.focusNodeId, view_mode: mode };
      renderProjectMap(root, state.graph, actions);
      root.querySelector(`.map-mode-button[data-mode="${mode}"]`)?.focus({ preventScroll: true });
    });
    modes.append(button);
  });
  introTools.append(modes);
  intro.append(introCopy, introTools);
  shell.append(intro);

  if (!nodes.length) {
    shell.append(element("p", "map-empty map-empty-page", "Haritada gösterilecek kayıt bulunamadı."));
    root.replaceChildren(shell);
    return;
  }

  const groups = new Map();
  visibleNodes.forEach((node) => {
    if (!groups.has(node.kind)) groups.set(node.kind, []);
    groups.get(node.kind).push(node);
  });
  groups.forEach((group) => group.sort((left, right) => left.id.localeCompare(right.id, "tr")));
  const layout = element("div", "project-map-layout");
  const lanes = element("div", "map-lanes");
  orderedKinds(groups).forEach((kind) => lanes.append(renderLane(kind, groups.get(kind), selectedNodeId, scopedActions)));
  layout.append(lanes, renderNodeInspector(state.graph, selectedNodeId, scopedActions));
  shell.append(layout);
  root.replaceChildren(shell);
}
