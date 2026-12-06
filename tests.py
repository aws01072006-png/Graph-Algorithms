"""
CSE 331
Project 6
tests.py
"""

import math
import random
import string
import unittest

from solution import Graph, Vertex


def is_valid_path(graph, search_result, begin_id, end_id):
    """
    Check a (path, cost) search result against the graph itself.
    Returns True for ([], 0), or for a path that starts at begin_id, ends at end_id,
    uses only edges that are in the graph, and whose edge weights add up to cost.
    """
    path, dist = search_result
    if not path:
        return dist == 0
    if path[0] != begin_id or path[-1] != end_id:
        return False
    length = 0
    for i in range(len(path) - 1):
        edge = graph.get_edge_by_ids(path[i], path[i + 1])
        if edge is None:
            return False  # path contains some edge not in the graph
        length += edge[2]
    return math.isclose(length, dist, rel_tol=1e-9, abs_tol=1e-9)


class GraphTests(unittest.TestCase):

    def test_bfs(self):
        graph = Graph()

        # (1) test on empty graph
        subject = graph.bfs('a', 'b')
        self.assertEqual(([], 0), subject)

        # (2) test on graph missing begin or dest
        graph.add_to_graph('a')
        subject = graph.bfs('a', 'b')
        self.assertEqual(([], 0), subject)
        subject = graph.bfs('b', 'a')
        self.assertEqual(([], 0), subject)

        # (3) test on graph with both vertices but no path
        graph.add_to_graph('b')
        subject = graph.bfs('a', 'b')
        self.assertEqual(([], 0), subject)

        # (4) test on single edge
        graph = Graph()
        graph.add_to_graph('a', 'b', 331)
        subject = graph.bfs('a', 'b')
        self.assertEqual((['a', 'b'], 331), subject)

        # (5) test on two edges
        graph = Graph()
        graph.add_to_graph('a', 'b', 331)
        graph.add_to_graph('b', 'c', 100)
        subject = graph.bfs('a', 'c')
        self.assertEqual((['a', 'b', 'c'], 431), subject)

        # (6) test on edge triangle and ensure one-edge path is taken
        # (bfs guarantees fewest-edge path, not least-weighted path)
        graph = Graph()
        graph.add_to_graph('a', 'b', 331)
        graph.add_to_graph('b', 'c', 100)
        graph.add_to_graph('a', 'c', 999)
        subject = graph.bfs('a', 'c')
        self.assertEqual((['a', 'c'], 999), subject)

        # (7) test on grid figure-8 and ensure fewest-edge path is taken
        graph = Graph(csvf='test_csvs/bfs/7.csv')

        subject = graph.bfs('bottomleft', 'topleft')
        self.assertEqual((['bottomleft', 'midleft', 'topleft'], 2), subject)

        graph.unvisit_vertices()  # mark all unvisited
        subject = graph.bfs('bottomright', 'topright')
        self.assertEqual((['bottomright', 'midright', 'topright'], 2), subject)

        graph.unvisit_vertices()  # mark all unvisited
        subject = graph.bfs('bottomleft', 'topright')
        self.assertIn(subject[0], [['bottomleft', 'midleft', 'topleft', 'topright'],
                                    ['bottomleft', 'midleft', 'midright', 'topright'],
                                    ['bottomleft', 'bottomright', 'midright', 'topright']])
        self.assertEqual(3, subject[1])

        # (8) test on the example graph from the lecture slides, starting from vertex a
        graph = Graph(csvf='test_csvs/bfs/8.csv')

        subject = graph.bfs('a', 'd')
        self.assertEqual((['a', 'b', 'd'], 4), subject)

        graph.unvisit_vertices()  # mark all unvisited
        subject = graph.bfs('a', 'f')
        self.assertEqual((['a', 'c', 'f'], 4), subject)

        graph.unvisit_vertices()  # mark all unvisited
        subject = graph.bfs('a', 'h')
        self.assertEqual((['a', 'e', 'h'], 4), subject)

        graph.unvisit_vertices()  # mark all unvisited
        subject = graph.bfs('a', 'g')
        self.assertEqual((['a', 'e', 'g'], 4), subject)

        graph.unvisit_vertices()  # mark all unvisited
        subject = graph.bfs('a', 'i')
        self.assertIn(subject[0], [['a', 'e', 'h', 'i'], ['a', 'e', 'g', 'i']])
        self.assertEqual(6, subject[1])

        # (9) test path which does not exist
        graph.unvisit_vertices()  # mark all unvisited
        graph.add_to_graph('z')
        subject = graph.bfs('a', 'z')
        self.assertEqual(([], 0), subject)

    def test_dfs(self):
        graph = Graph()

        # (1) empty / missing vertex cases mirror bfs
        self.assertEqual(([], 0), graph.dfs('a', 'b'))

        graph.add_to_graph('a')
        self.assertEqual(([], 0), graph.dfs('a', 'b'))
        self.assertEqual(([], 0), graph.dfs('b', 'a'))

        graph.add_to_graph('b')
        self.assertEqual(([], 0), graph.dfs('a', 'b'))

        # (2) single edge
        graph = Graph()
        graph.add_to_graph('a', 'b', 331)
        self.assertEqual((['a', 'b'], 331), graph.dfs('a', 'b'))

        # (3) two-edge path
        graph = Graph()
        graph.add_to_graph('a', 'b', 331)
        graph.add_to_graph('b', 'c', 100)
        self.assertEqual((['a', 'b', 'c'], 431), graph.dfs('a', 'c'))

        # (4) triangle — DFS depth-first may prefer longer hop-count path than BFS
        graph = Graph()
        graph.add_to_graph('a', 'b', 331)
        graph.add_to_graph('b', 'c', 100)
        graph.add_to_graph('a', 'c', 999)
        subject = graph.dfs('a', 'c')
        self.assertEqual((['a', 'b', 'c'], 431), subject)

        # (5) slide graph from bfs test 8 — DFS path exists but need not match BFS hop count
        graph = Graph(csvf='test_csvs/bfs/8.csv')
        subject = graph.dfs('a', 'd')
        self.assertEqual((['a', 'b', 'd'], 4), subject)

        graph.unvisit_vertices()
        subject = graph.dfs('a', 'f')
        self.assertEqual((['a', 'c', 'f'], 4), subject)

    def test_dijkstra(self):
        graph = Graph()

        # (1) edge cases
        self.assertEqual(([], 0), graph.dijkstra('a', 'b'))

        graph.add_to_graph('a')
        self.assertEqual(([], 0), graph.dijkstra('a', 'b'))

        graph.add_to_graph('b')
        self.assertEqual(([], 0), graph.dijkstra('a', 'b'))

        # (2) single edge
        graph = Graph()
        graph.add_to_graph('a', 'b', 331)
        self.assertEqual((['a', 'b'], 331), graph.dijkstra('a', 'b'))

        # (3) triangle — minimum weight path, not minimum hops
        graph = Graph()
        graph.add_to_graph('a', 'b', 331)
        graph.add_to_graph('b', 'c', 100)
        graph.add_to_graph('a', 'c', 999)
        self.assertEqual((['a', 'b', 'c'], 431), graph.dijkstra('a', 'c'))

        # (4) tollway graph matches known optimal costs
        graph = Graph(csvf='test_csvs/astar/tollway_graph_csv.csv')
        # coordinates: each town sits on its interchange (the edge between them weighs 0) and every
        # coordinate is halved, so no edge is shorter than the distance between its endpoints
        positions = [(0, 0), (2, 0), (4, 0), (7, 0), (10, 0), (12, 0), (2, 5), (6, 4), (12, 5), (5, 9),
                     (8, 8), (12, 8), (8, 10), (0, 0),
                     (4, 0), (10, 0), (10, 0), (8, 8), (8, 10), (12, 8)]
        for index, v_id in enumerate(list(graph.vertices)):
            graph.vertices[v_id].x, graph.vertices[v_id].y = positions[index][0] / 2, positions[index][1] / 2

        subject = graph.dijkstra('Franklin Grove', 'Northbrook')
        self.assertEqual((['Franklin Grove', 'A', 'B', 'G', 'J', 'M', 'Northbrook'], 22), subject)

        graph.unvisit_vertices()
        subject = graph.dijkstra('Franklin Grove', 'Joliet')
        self.assertEqual((['Franklin Grove', 'A', 'B', 'G', 'H', 'D', 'E', 'Joliet'], 35), subject)

    def test_a_star(self):

        # PART ONE -- SMALLER TEST CASES

        # === Edge Cases === #

        # (1) test on empty graph
        graph = Graph()
        subject = graph.a_star('a', 'b', lambda v1, v2: 0)
        self.assertEqual(([], 0), subject)

        # (2) start/end vertex does not exist
        graph = Graph()
        graph.add_to_graph('a')
        # (2.1) start vertex
        subject = graph.a_star('b', 'a', lambda v1, v2: 0)
        self.assertEqual(([], 0), subject)
        # (2.2) end vertex
        subject = graph.a_star('a', 'b', lambda v1, v2: 0)
        self.assertEqual(([], 0), subject)

        # (3) test for path which does not exist
        graph = Graph()
        graph.add_to_graph('a', 'b')
        subject = graph.a_star('b', 'a', lambda v1, v2: 0)
        self.assertEqual(([], 0), subject)

        # === (A) Grid graph tests ===#
        graph = Graph()

        # (1) test on nxn grid from corner to corner: should shoot diagonal
        # (shortest path is unique, so each heuristic will return the same path)
        grid_size = 5
        for x in range(grid_size):
            for y in range(grid_size):
                idx = f"{x},{y}"
                # coordinates are halved, so no edge is shorter than the distance between its endpoints
                graph.vertices[idx] = Vertex(idx, x / 2, y / 2)
        for x in range(grid_size):
            for y in range(grid_size):
                if x < grid_size - 1:
                    graph.add_to_graph(f"{x},{y}", f"{x + 1},{y}", 1)
                    graph.add_to_graph(f"{x + 1},{y}", f"{x},{y}", 1)
                if y < grid_size - 1:
                    graph.add_to_graph(f"{x},{y}", f"{x},{y + 1}", 1)
                    graph.add_to_graph(f"{x},{y + 1}", f"{x},{y}", 1)
                if x < grid_size - 1 and y < grid_size - 1:
                    graph.add_to_graph(f"{x},{y}", f"{x + 1},{y + 1}", math.sqrt(2))
                    graph.add_to_graph(f"{x + 1},{y + 1}", f"{x},{y}", math.sqrt(2))

        for metric in [Vertex.euclidean_distance, Vertex.taxicab_distance]:
            subject = graph.a_star('0,0', '4,4', metric)
            self.assertEqual(['0,0', '1,1', '2,2', '3,3', '4,4'], subject[0])
            self.assertAlmostEqual((grid_size - 1) * math.sqrt(2),subject[1])
            graph.unvisit_vertices()

        # (2) test on nxn grid with penalty for shooting diagonal
        # (the shortest path is not unique: many paths cost 8, and any one of them is accepted)
        for x in range(grid_size - 1):
            for y in range(grid_size - 1):
                graph.add_to_graph(f"{x},{y}", f"{x + 1},{y + 1}", 3)
                graph.add_to_graph(f"{x + 1},{y + 1}", f"{x},{y}", 3)

        for metric in [Vertex.euclidean_distance, Vertex.taxicab_distance]:
            subject = graph.a_star('0,0', '4,4', metric)
            self.assertTrue(is_valid_path(graph, subject, '0,0', '4,4'))
            self.assertEqual(8, subject[1])
            graph.unvisit_vertices()

        # === (B) Tollway graph tests ===#
        graph = Graph(csvf='test_csvs/astar/tollway_graph_csv.csv')
        # coordinates: each town sits on its interchange (the edge between them weighs 0) and every
        # coordinate is halved, so no edge is shorter than the distance between its endpoints
        positions = [(0, 0), (2, 0), (4, 0), (7, 0), (10, 0), (12, 0), (2, 5), (6, 4), (12, 5), (5, 9), (8, 8), (12, 8),
                     (8, 10), (0, 0),
                     (4, 0), (10, 0), (10, 0), (8, 8), (8, 10), (12, 8)]

        for index, v_id in enumerate(list(graph.vertices)):
            graph.vertices[v_id].x, graph.vertices[v_id].y = positions[index][0] / 2, positions[index][1] / 2

        # UNCOMMENT THE LAST TWO LINES OF THIS BLOCK TO SEE THE GRAPH
        # MAKE SURE TO HAVE MATPLOTLIB INSTALLED
        #
        # Run this in terminal if you do not:
        # pip install matplotlib
        #
        # If line above does not work try : pip3 install matplotlib
        #
        # graph.plot_show = True
        # graph.plot()

        for metric in [Vertex.euclidean_distance, Vertex.taxicab_distance]:
            # (3) test Franklin Grove to Northbrook shortest path in both directions
            # (shortest path is unique, so each heuristic will return the same path)
            subject = graph.a_star('Franklin Grove', 'Northbrook', metric)
            solution = (['Franklin Grove', 'A', 'B', 'G', 'J', 'M', 'Northbrook'], 22)
            self.assertEqual(solution, subject)
            graph.unvisit_vertices()

            subject = graph.a_star('Northbrook', 'Franklin Grove', metric)
            solution = (['Northbrook', 'M', 'J', 'G', 'B', 'A', 'Franklin Grove'], 22)
            self.assertEqual(solution, subject)
            graph.unvisit_vertices()

            # (4) test Franklin Grove to Joliet shortest path - bypass expensive tollway path
            # (shortest path is unique, so each heuristic will return the same path)
            subject = graph.a_star('Franklin Grove', 'Joliet', metric)
            solution = (['Franklin Grove', 'A', 'B', 'G', 'H', 'D', 'E', 'Joliet'], 35)
            self.assertEqual(solution, subject)
            graph.unvisit_vertices()

            subject = graph.a_star('Joliet', 'Franklin Grove', metric)
            solution = (['Joliet', 'E', 'D', 'H', 'G', 'B', 'A', 'Franklin Grove'], 35)
            self.assertEqual(solution, subject)
            graph.unvisit_vertices()

            # (5) test Joliet to Chicago shortest path - bypass expensive tollway path
            # (two paths tie at cost 35, and either one is accepted)
            subject = graph.a_star('Joliet', 'Chicago', metric)
            self.assertTrue(is_valid_path(graph, subject, 'Joliet', 'Chicago'))
            self.assertEqual(35, subject[1])
            graph.unvisit_vertices()

            subject = graph.a_star('Chicago', 'Joliet', metric)
            self.assertTrue(is_valid_path(graph, subject, 'Chicago', 'Joliet'))
            self.assertEqual(35, subject[1])
            graph.unvisit_vertices()

            # (6) test Northbrook to Belvidere
            # (two paths tie at cost 8, and either one is accepted)
            subject = graph.a_star('Northbrook', 'Belvidere', metric)
            self.assertTrue(is_valid_path(graph, subject, 'Northbrook', 'Belvidere'))
            self.assertEqual(8, subject[1])
            graph.unvisit_vertices()

            subject = graph.a_star('Belvidere', 'Northbrook', metric)
            self.assertTrue(is_valid_path(graph, subject, 'Belvidere', 'Northbrook'))
            self.assertEqual(8, subject[1])
            graph.unvisit_vertices()

        # PART 2 -- BIGGER TEST CASES

        # === (C) Random graph tests ===#
        # (1) initialize vertices of Euclidean and Taxicab weighted random graphs
        random.seed(331)
        probability = 0.5  # probability that two vertices are connected
        e_graph, t_graph = Graph(), Graph()
        vertices = []
        for s in string.ascii_lowercase:
            x, y = random.randint(0, 100), random.randint(0, 100)
            vertices.append(Vertex(s, x, y))  # used for coordinates only
            # each graph gets its own Vertex objects, so the two graphs share no state
            e_graph.vertices[s], t_graph.vertices[s] = Vertex(s, x, y), Vertex(s, x, y)
            e_graph.size += 1
            t_graph.size += 1

        # (2) construct adjacency matrix with edges weighted by appropriate distance metric
        e_matrix = [[None] + [s for s in string.ascii_lowercase]]
        t_matrix = [[None] + [s for s in string.ascii_lowercase]]
        for i in range(1, len(e_matrix[0])):
            e_row = [e_matrix[0][i]]
            t_row = [t_matrix[0][i]]
            for j in range(1, len(e_matrix[0])):
                connect = (random.random() < probability)  # connect if random draw in (0,1) < probability
                e_weighted_dist, t_weighted_dist = None, None
                if i != j and connect:
                    e_dist = vertices[i - 1].euclidean_distance(vertices[j - 1])
                    t_dist = vertices[i - 1].taxicab_distance(vertices[j - 1])
                    weight = (random.randint(1, 10))  # choose a random weight between 1 and 10
                    e_weighted_dist = e_dist * weight  # create realistic weighted dist
                    t_weighted_dist = t_dist * weight  # create realistic weighted dist
                e_row.append(e_weighted_dist)
                t_row.append(t_weighted_dist)
            e_matrix.append(e_row)
            t_matrix.append(t_row)
        e_graph.matrix2graph(e_matrix)
        t_graph.matrix2graph(t_matrix)

        # (3) test all 26 x 26 pairwise A* traversals across both random graphs: every result must be
        # a valid path, and the costs must add up to the totals below.
        # On these graphs every edge weighs at least the distance between its endpoints, so both
        # heuristics are admissible and consistent and A* must return minimum-cost paths.
        # Expected totals precomputed independently.
        e_total, t_total = 0, 0
        for begin in vertices:
            for end in vertices:
                if begin != end:
                    subject = e_graph.a_star(begin.id, end.id, Vertex.euclidean_distance)
                    self.assertTrue(is_valid_path(e_graph, subject, begin.id, end.id))
                    e_total += subject[1]
                    e_graph.unvisit_vertices()

                    subject = t_graph.a_star(begin.id, end.id, Vertex.taxicab_distance)
                    self.assertTrue(is_valid_path(t_graph, subject, begin.id, end.id))
                    t_total += subject[1]
                    t_graph.unvisit_vertices()
        self.assertAlmostEqual(83237.46982, e_total, places=3)
        self.assertAlmostEqual(102595, t_total, places=3)

    def test_topological_sort(self):
        graph = Graph()
        self.assertEqual([], graph.topological_sort())

        graph.add_to_graph('A', 'B')
        graph.add_to_graph('A', 'C')
        graph.add_to_graph('B', 'D')
        order = graph.topological_sort()
        self.assertEqual(4, len(order))
        self.assertLess(order.index('A'), order.index('B'))
        self.assertLess(order.index('A'), order.index('C'))
        self.assertLess(order.index('B'), order.index('D'))

        # course-style chain
        prereq = Graph()
        prereq.add_to_graph('calc1', 'calc2', 0)
        prereq.add_to_graph('calc2', 'linear', 0)
        prereq.add_to_graph('discrete', 'linear', 0)
        order = prereq.topological_sort()
        self.assertEqual(4, len(order))
        self.assertLess(order.index('calc1'), order.index('calc2'))
        self.assertLess(order.index('calc2'), order.index('linear'))
        self.assertLess(order.index('discrete'), order.index('linear'))

        cycle = Graph()
        cycle.add_to_graph('A', 'B')
        cycle.add_to_graph('B', 'C')
        cycle.add_to_graph('C', 'A')
        self.assertEqual([], cycle.topological_sort())

        # cycle that can be reached from a vertex which is not on it
        tail = Graph()
        tail.add_to_graph('S', 'A')
        tail.add_to_graph('A', 'B')
        tail.add_to_graph('B', 'A')
        self.assertEqual([], tail.topological_sort())

    def test_compare_routes(self):
        graph = Graph()
        result = graph.compare_routes('a', 'b', Vertex.euclidean_distance)
        self.assertFalse(result['same_cost'])
        self.assertEqual(([], 0), result['dijkstra'])
        self.assertEqual(([], 0), result['a_star'])

        graph = Graph()
        graph.vertices['A'] = Vertex('A', 0, 0)
        graph.vertices['B'] = Vertex('B', 1, 0)
        graph.vertices['C'] = Vertex('C', 2, 0)
        graph.size = 3
        graph.add_to_graph('A', 'B', 2)
        graph.add_to_graph('B', 'C', 3)

        result = graph.compare_routes('A', 'C', Vertex.euclidean_distance)
        self.assertTrue(result['same_cost'])
        self.assertEqual(5, result['dijkstra'][1])
        self.assertEqual(5, result['a_star'][1])
        self.assertEqual(result['dijkstra'][1], result['a_star'][1])

        graph = Graph(csvf='test_csvs/astar/tollway_graph_csv.csv')
        # coordinates: each town sits on its interchange (the edge between them weighs 0) and every
        # coordinate is halved, so no edge is shorter than the distance between its endpoints
        positions = [(0, 0), (2, 0), (4, 0), (7, 0), (10, 0), (12, 0), (2, 5), (6, 4), (12, 5), (5, 9),
                     (8, 8), (12, 8), (8, 10), (0, 0),
                     (4, 0), (10, 0), (10, 0), (8, 8), (8, 10), (12, 8)]
        for index, v_id in enumerate(list(graph.vertices)):
            graph.vertices[v_id].x, graph.vertices[v_id].y = positions[index][0] / 2, positions[index][1] / 2

        for metric in [Vertex.euclidean_distance, Vertex.taxicab_distance]:
            result = graph.compare_routes('Franklin Grove', 'Northbrook', metric)
            self.assertTrue(result['same_cost'])
            self.assertEqual(22, result['dijkstra'][1])
            self.assertEqual(22, result['a_star'][1])
            graph.unvisit_vertices()


if __name__ == '__main__':
    unittest.main()
