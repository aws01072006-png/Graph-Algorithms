_# Project 6: Graph Algorithms

**CSE 331**

**Due:** See the Project 6 assignment on D2L. You have **two weeks** to complete this project, including implementation, testing, verification, and sign-off.

_This is not a team project. Do not copy someone else's work._

---

## Project Overview

Graphs model networks: roads, course prerequisites, social links, and state machines. In this project you implement the core graph algorithms from CSE 331 — not just one shortest-path routine, but a **full toolkit** you can compare and reason about.

![Graph algorithms toolkit overview](imgs/graph_hero.svg)

You will implement:

1. **BFS** — fewest-edge (unweighted-layer) path finding  
2. **DFS** — depth-first exploration and first-path discovery  
3. **Dijkstra** — minimum-weight shortest paths (non-negative edges)  
4. **A\*** — goal-directed search with a heuristic  
5. **Topological sort** — valid ordering of a DAG (or detect a cycle)  
6. **`compare_routes`** — run Dijkstra and A\* on the same query and compare costs  

In professional software engineering, writing code is only part of the job. Engineers are expected to verify an implementation against the stated requirements, validate its behavior with tests, and evaluate whether required data-structure invariants still hold before they approve work for release.

**What you submit on D2L:** exactly one file, named `solution.py`.
**What you do not submit:** a video, a project-package MCQ, or a separate certification form.

The project-submission portion of the grade is **pass/fail**. Submitted code is **not executed** and is **not graded for correctness**. Credit requires an on-time file named exactly `solution.py` with the Engineering Verification and Validation Sign-Off completed at the top of the file.

AI assistance is permitted during project development. You are responsible for reviewing, testing, validating, verifying, and understanding the complete solution. Passing the supplied tests is evidence, but not proof, of correctness. Understanding is assessed separately through the Project Validation Quiz and ARCs.

---

## Learning Objectives

By completing this project, you will be able to:

1. Represent a directed, weighted graph using the provided adjacency-map `Graph` class.
2. Implement BFS and DFS and explain when each is appropriate.
3. Implement Dijkstra's algorithm for minimum-weight paths with non-negative edge weights.
4. Implement A\* with `f(v) = g(v) + h(v)` and explain how it differs from Dijkstra.
5. Topologically sort a DAG and detect cycles.
6. Compare algorithm outputs (`compare_routes`) and explain trade-offs in time, auxiliary space, and correctness guarantees.
7. Explain algorithmic correctness, edge cases, and complexity in your own words.
8. Verify correctness using unit tests and evaluate whether required data-structure invariants hold.

---

## Programming Requirements

### Required header in `solution.py`

Your `solution.py` must begin with this exact block. Type your name after `Engineer Name:`.

```python
# ENGINEERING VERIFICATION AND VALIDATION SIGN-OFF
# Engineer Name:
#
# By signing my name above, I confirm that I have reviewed this
# implementation as a software engineer would before approving work
# for release. I verified it against the stated requirements, validated
# its behavior with tests, and evaluated whether it preserves the
# required data-structure invariants.
#
# Based on the evidence I collected, I am willing to attach my name
# to this solution and sign off on its submission. I accept professional
# responsibility for the complete solution, including any portions
# developed with generative AI assistance.
```


### Prohibited Operations

These are requirements of the specification. A solution that uses them does not meet the spec, even if it passes the tests.

| Not permitted | Why |
|---------------|-----|
| Changing function signatures | The tests call the given signatures |
| Modifying the provided `Vertex`, `PriorityQueue`, or `Graph` helper code | Your algorithms and the tests rely on the provided behavior |
| `queue.PriorityQueue` or `heapq` calls of your own in `dijkstra` / `a_star` | Use the provided `PriorityQueue`, which supports `update` |
| `get_outgoing_edges()` for neighbor iteration in the path finders | It returns a set, so the order is not deterministic; iterate `vertex.adj` |
| Rebuilding the path by hand instead of calling `build_path` | Path reconstruction must use the provided helper |
| `list.insert(0, ...)` in a loop | Each call shifts the whole list; append and reverse once |
| An `a_star` that ignores `metric` | That is Dijkstra, not A\* |

---

## class `Vertex`, class `Graph`, and class `PriorityQueue`

**DO NOT MODIFY:** the `Vertex` class, the `PriorityQueue` class, and every `Graph` method above the `Modify Graph Methods Below` banner in `solution.py`. Read the provided code before you start.

### `class Vertex`

- Attributes: `id` (unique string), `adj` (dictionary `{neighbor_id: weight}` of outgoing edges), `visited` (boolean flag), `x` and `y` (coordinates used by the heuristics)
- `euclidean_distance(other)` / `taxicab_distance(other)`: the two metrics passed to `a_star` and `compare_routes`
- `deg()` and `get_outgoing_edges()`: provided helpers

### `class Graph`

Attributes:

- `vertices`: dictionary `{vertex_id: Vertex}`
- `size`: number of vertices

Provided helpers you will call frequently:

- `get_vertex_by_id(v_id)`: the `Vertex`, or `None` if it is not in the graph
- `unvisit_vertices()`: reset every `visited` flag to `False`
- `build_path(back_edges, begin_id, end_id)`: given `{vertex_id: predecessor_id}`, return `(path, cost)`

Also provided: `add_to_graph`, `get_edge_by_ids`, `get_all_vertices`, `get_all_edges`, the matrix/CSV helpers, and an optional `plot()`.

![Path reconstruction with build_path](imgs/path_reconstruction.svg)

### `class PriorityQueue`

An updateable min-heap for `dijkstra` and `a_star`.

- `push(priority, vertex)`: add a vertex
- `pop()`: remove and return `(priority, vertex)` with the lowest priority, and mark that vertex `visited`
- `update(new_priority, vertex)`: change the priority of a vertex that is currently in the queue
- `empty()`: `True` when nothing is left

`update` does not remove the old entry from the heap. It marks that entry invalid and pushes a new one, so the heap can hold up to O(V + E) entries. This is why `dijkstra` and `a_star` need O(V + E) auxiliary space.

### `Graph` methods and required complexity

| Method | Requirement | Time | Auxiliary Space |
|---|---|---|---|
| `bfs(begin_id, end_id)` | Fewest-edge path using `queue.SimpleQueue` | O(V + E) | O(V) |
| `dfs(begin_id, end_id)` | First path found in depth-first order | O(V + E) | O(V) |
| `dijkstra(begin_id, end_id)` | Minimum-weight path; priority is `g(v)` | O((V + E) log V) | O(V + E) |
| `a_star(begin_id, end_id, metric)` | Path search with priority `f(v) = g(v) + h(v)`; minimum weight when the heuristic is admissible and consistent | O((V + E) log V) | O(V + E) |
| `topological_sort()` | Topological order of a DAG; `[]` on a cycle | O(V + E) | O(V) |
| `compare_routes(begin_id, end_id, metric)` | Application: run `dijkstra` and `a_star`, compare costs | n/a | n/a |

### Implementation Notes

1. All edge weights are **non-negative**, and every edge is **directed**: `u.adj[v] = w` is one edge from `u` to `v`.
2. The four path finders return **`(path, cost)`**: `path` is a list of vertex id strings from `begin_id` to `end_id`, and `cost` is the sum of the edge weights along it.
3. If either vertex is missing, or no path exists, a path finder returns **`([], 0)`**.
4. You are guaranteed `begin_id != end_id` for path searches.
5. Iterate neighbors with **`vertex.adj`**, in the order `adj` stores them. Do not use `get_outgoing_edges()`.
6. When a path is found, **call `build_path`** to reconstruct it. Do not use `list.insert(0, ...)` in a loop.
7. `dijkstra` and `a_star` must use the provided **`PriorityQueue`**.
8. Heuristic metrics are `Vertex.euclidean_distance` or `Vertex.taxicab_distance`.
9. When several paths tie for the minimum weight, any one of them is a correct answer for `dijkstra` and `a_star`. The spec does not fix a tie-breaking rule.
10. When you report space complexity, say **auxiliary space** and explain *what* uses memory (see Project 1's primer).
11. Docstrings are **not** provided — use Project 1 as a template ([PEP 257](https://peps.python.org/pep-0257/)).

---

### `bfs(begin_id, end_id)`

Breadth-first search using **`queue.SimpleQueue`**.

- Explore layer by layer from `begin_id`.
- Returns **`(path, cost)`** where `path` is a list of vertex id strings and `cost` is the sum of edge weights along the path.
- Among paths with the **fewest edges**, BFS finds one first (not necessarily minimum total weight).
- **Time:** O(V + E) · **Auxiliary space:** O(V)

---

### `dfs(begin_id, end_id)`

Depth-first search (recursive or explicit stack).

- Explore deeply before backtracking.
- Explore neighbors in **`adj` order**: the first neighbor stored in `adj` is explored first. An explicit-stack version must preserve this order.
- Returns the **first complete path** found in DFS tree order — **not** guaranteed fewest edges or minimum weight.
- Still must call **`build_path`** when the target is reached.
- **Time:** O(V + E) · **Auxiliary space:** O(V) (stack / recursion)

![BFS vs DFS](imgs/bfs_dfs.svg)

**Worked contrast (triangle graph):**

| Edge | Weight |
|------|--------|
| a → b | 331 |
| b → c | 100 |
| a → c | 999 |

- **BFS** `a → c`: path `['a','c']`, cost **999** (one edge)  
- **DFS** `a → c`: path `['a','b','c']`, cost **431** (dives through `b` first)  
- **Dijkstra / A\*** `a → c`: path `['a','b','c']`, cost **431** (minimum weight)

---

### `dijkstra(begin_id, end_id)`

Dijkstra's algorithm with the provided **`PriorityQueue`**.

- Priority key is **`g(v)`** — best known distance from source.
- **Do not** add a heuristic term; that is A\*.
- **Time:** O((V + E) log V) · **Auxiliary space:** O(V + E) (the provided `PriorityQueue` keeps invalidated entries)

---

### `a_star(begin_id, end_id, metric)`

A\* search with **`f(v) = g(v) + h(v)`**.

- **`g(v)`** — best known path cost from source (same as Dijkstra).
- **`h(v)`** — `metric(target_vertex, v)` using the supplied callable (Euclidean or taxicab).
- Use the provided **`PriorityQueue`** with **`update`**.
- **Implementations that ignore the heuristic receive no A\* credit** (do not submit Dijkstra labeled as A\*).
- **Time:** O((V + E) log V) · **Auxiliary space:** O(V + E) (the provided `PriorityQueue` keeps invalidated entries)

![Dijkstra vs A*](imgs/dijkstra_astar.svg)

A\* returns a minimum-weight path **only when the heuristic is admissible and consistent**: admissible means `h(v)` never overestimates the remaining cost to the target, and consistent means `h(u) <= w(u, v) + h(v)` for every edge `u → v`. Under those two conditions A\* finds the same optimal **cost** as Dijkstra, often after exploring fewer vertices.

---

### `topological_sort()`

Return a **list of vertex ids** in topological order for this directed graph.

- Every edge `u → v` must appear with **`u` before `v`** in the list.
- If a **cycle** exists, return **`[]`**.
- Empty graph → **`[]`**.
- Kahn's algorithm (in-degree queue) or DFS finish-times are both acceptable.
- **Time:** O(V + E) · **Auxiliary space:** O(V)

![Topological sort on prerequisites](imgs/topological_sort.svg)

**Example:** edges `calc1→calc2`, `calc2→linear`, `discrete→linear`  
Valid output: `['calc1', 'discrete', 'calc2', 'linear']` (other valid orderings may exist).

---

## Application: `compare_routes`

### `compare_routes(begin_id, end_id, metric)`

Campus logistics check: run **both** weighted shortest-path algorithms on the same query.

```python
{
    "dijkstra": (path_list, cost),
    "a_star": (path_list, cost),
    "same_cost": bool   # True when both found a path and costs match
}
```

Requirements:

- Call **your** `dijkstra` and **your** `a_star`.
- Call **`unvisit_vertices()`** between runs.
- `same_cost` is `True` only when both paths exist and costs are equal.
- On missing vertices or unreachable targets, both entries should be `([], 0)` and `same_cost` is `False`.

This function is included in the supplied tests. Compare Dijkstra and A\* on the same query and be able to explain the cost comparison.

---

## Testing Requirements

Run locally from the project folder (where `test_csvs/` lives):

```bash
python3 -m unittest tests.py -v
```

**Dependency note:** `numpy` is used by the provided `Graph` CSV loader. Install with `pip install numpy` if needed.

The local test suite totals **70 points**:

| Test | Points | Focus |
|------|-------:|-------|
| `test_bfs` | 10 | BFS path + edge cases |
| `test_dfs` | 10 | DFS first-path behavior |
| `test_dijkstra` | 14 | Minimum-weight paths |
| `test_a_star` | 20 | Heuristic search + grid/tollway/random |
| `test_topological_sort` | 10 | DAG ordering + cycle detection |
| `test_compare_routes` | 6 | Dijkstra vs A\* agreement |

**70** local-suite points across **6 tests**. The points show the relative weight of each test; `unittest` itself reports each test as pass or fail.

Passing the supplied tests is evidence, but not proof, of correctness. Understanding is assessed separately through the Project Validation Quiz and ARCs.

---

## Engineering sign-off

In professional software development, a project manager may ask:

> “Have you verified and validated this work—and are you willing to sign your name to it?”

That is the purpose of this sign-off. It is not a statement about who typed each line. It is an engineering approval: you reviewed the implementation, checked it against the requirements, tested its behavior, evaluated its invariants, and decided that the available evidence is strong enough for you to approve the submission.

Generative AI may assist with development, but it cannot accept professional responsibility for the result. Your signature means that you are willing to stand behind the complete solution.

Place this exact block at the top of `solution.py` and type your name after `Engineer Name:`:

```python
# ENGINEERING VERIFICATION AND VALIDATION SIGN-OFF
# Engineer Name:
#
# By signing my name above, I confirm that I have reviewed this
# implementation as a software engineer would before approving work
# for release. I verified it against the stated requirements, validated
# its behavior with tests, and evaluated whether it preserves the
# required data-structure invariants.
#
# Based on the evidence I collected, I am willing to attach my name
# to this solution and sign off on its submission. I accept professional
# responsibility for the complete solution, including any portions
# developed with generative AI assistance.
```

## Submission

Upload **exactly one file** on D2L: `solution.py`.

The project-submission portion of the grade is **pass/fail**. Submitted code is **not executed** and is **not graded for correctness**.

Credit requires:

1. An on-time file named exactly `solution.py`.
2. The Engineering Verification and Validation Sign-Off completed at the top of the file.

No video or project-package MCQ is submitted. No separate certification form is required.

AI assistance is permitted during project development. You are responsible for reviewing, testing, validating, verifying, and understanding the complete solution. Passing the supplied tests is evidence, but not proof, of correctness. Understanding is assessed separately through the Project Validation Quiz and ARCs.

### Files provided

- `specs.md` — this document
- `solution.py` — starter file; implement the required methods here
- `tests.py` — the supplied unit test suite for local verification and validation
- `imgs/` — diagrams referenced by this document
- `test_csvs/` — graph fixtures used by the tests; keep this folder beside `tests.py`

### How to submit on D2L

1. Complete `solution.py` locally.
2. Run `python3 -m unittest tests.py -v` and use the results as evidence for your sign-off.
3. Complete the Engineering Verification and Validation Sign-Off at the top of the file.
4. Open the **Project 6** assignment on D2L.
5. Upload **only** `solution.py`.
6. Click **Submit**.

## Submission checklist

- [ ] The file I will upload is named exactly `solution.py`.
- [ ] The Engineering Verification and Validation Sign-Off is at the top of the file.
- [ ] I typed my name after `Engineer Name:`.
- [ ] I reviewed the implementation against the stated requirements.
- [ ] I validated behavior with the supplied tests.
- [ ] I evaluated whether the required data-structure invariants still hold.
- [ ] I am willing to attach my name to the complete solution, including any portions developed with generative AI assistance.
- [ ] I uploaded only `solution.py` on the Project 6 D2L assignment.

## Frequently Asked Questions

**What do I upload?**
Exactly one file: `solution.py`.

**Is the submitted code graded for correctness?**
No. The project-submission portion is pass/fail for an on-time `solution.py` with a completed sign-off. Submitted code is not executed.

**Where is understanding assessed?**
On the Project Validation Quiz and ARCs, not by executing the uploaded file.

**May I use AI?**
Yes, during project development. You remain responsible for the complete solution. Generative AI cannot accept professional responsibility for the result.

**Do I submit a video?**
No.

**Do I submit project-package multiple-choice questions?**
No.

**Do I need a separate certification form?**
No. The sign-off in `solution.py` is the engineering approval.

**Do I need to implement `compare_routes`?**
Yes. It is required for the local tests even though it is an application of your `dijkstra` and `a_star`.

**Why implement both Dijkstra and A\*?**
Dijkstra is the baseline optimal-weight algorithm. A\* adds a heuristic to guide search. Comparing them shows what the heuristic changes and what it does not.

**Does DFS return a shortest path?**
No. It returns the first path found in DFS order.

**Does BFS return a minimum-weight path?**
Not necessarily. It finds a path with the fewest **edges**, which may have large weights.

**Must I use the provided PriorityQueue?**
Yes, for Dijkstra and A\*.

**Can I use `queue.PriorityQueue` instead?**
Use the provided **`PriorityQueue`** class (supports `update`). Standard library `PriorityQueue` does not.

**What if topological sort sees a cycle?**
Return **`[]`**.

**Can I change function signatures if my logic still works?**
No. Keep the provided signatures.

**Can I modify the provided classes?**
No. `Vertex`, `PriorityQueue`, and the provided `Graph` helpers stay as they are.

**Do I need matplotlib?**
Only if you enable `plot_show=True` for debugging. The supplied tests do not require it.

**Do the tests need `numpy`?**
Yes. The provided `Graph` CSV loader uses `numpy`. Install with `pip install numpy` if needed._

