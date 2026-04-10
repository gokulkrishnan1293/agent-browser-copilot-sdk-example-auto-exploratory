from dataclasses import dataclass, field


@dataclass
class PageNode:
    url: str
    title: str = ""
    page_type: str = "unknown"
    observation: str = ""
    key_elements: list = field(default_factory=list)
    workflow: str = "unknown"
    screenshot: str = ""


@dataclass
class FlowEdge:
    from_url: str
    to_url: str
    action: str
    reasoning: str = ""
    workflow: str = "unknown"


@dataclass
class AppGraph:
    start_url: str = ""
    nodes: list = field(default_factory=list)       # list[PageNode] — same URL allowed across workflows
    edges: list = field(default_factory=list)       # list[FlowEdge]
    workflows: dict = field(default_factory=dict)   # workflow_name -> [urls]
    auth_done: bool = False

    def add_page(self, node: PageNode):
        self.nodes.append(node)
        if node.workflow not in ("unknown", ""):
            self.workflows.setdefault(node.workflow, [])
            if node.url not in self.workflows[node.workflow]:
                self.workflows[node.workflow].append(node.url)

    def add_edge(self, edge: FlowEdge):
        key = (edge.from_url, edge.to_url, edge.workflow)
        if not any((e.from_url, e.to_url, e.workflow) == key for e in self.edges):
            self.edges.append(edge)

    def visited_urls(self) -> list:
        """Unique URLs seen so far (order preserved) — passed to LLM as context."""
        return list(dict.fromkeys(n.url for n in self.nodes))
