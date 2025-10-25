#STUDENT NAME: Rafael Caçador
#STUDENT NUMBER: 107370

#DISCUSSED TPI-1 WITH: (names and numbers):


from tree_search import *
from strips import *
from blocksworld2 import *

class MyNode(SearchNode):

    def __init__(self, state, parent, problem=None, action=None):
        super().__init__(state, parent)

        if parent is None:
            self.depth = 0
        else:
            self.depth = parent.depth + 1

        if parent is None:
            self.cost = 0
        else:
            step_cost = problem.domain.cost(parent.state, action)
            self.cost = parent.cost + step_cost

        if problem is None:
            self.heuristic = 0
        else:
            self.heuristic = problem.domain.heuristic(state, problem.goal)

class MyTree(SearchTree):

    def __init__(self, problem, strategy='breadth'):
        self.problem = problem
        self.strategy = strategy

        root = MyNode(problem.initial, None, problem=problem, action=None)

        self.open_nodes = [root]
        self.solution = None

        self.terminal = 0
        self.non_terminal = 0
        self.solution_cost = None

        self.hybrid_mode = 'cost'
        self.hybrid_threshold = root.heuristic / 2


    def hybrid_add_to_open(self, lnewnodes):
        self.open_nodes.extend(lnewnodes)

        for n in lnewnodes:
            if n.cost > self.hybrid_threshold:
                self.hybrid_mode = 'greedy'
                break

        if self.hybrid_mode == 'cost':
            self.open_nodes.sort(
                key=lambda nd: (nd.cost, nd.depth, str(nd.state))
            )
        else:
            self.open_nodes.sort(
                key=lambda nd: (nd.heuristic, nd.depth, str(nd.state))
            )


    def search2(self):
        while self.open_nodes != []:
            node = self.open_nodes.pop(0)

            if self.problem.goal_test(node.state):
                self.terminal += 1
                self.terminal += len(self.open_nodes)
                self.solution = node
                self.solution_cost = node.cost

                return self.get_path(node)

            path_to_node = self.get_path(node)

            lnewnodes = []
            for a in self.problem.domain.actions(node.state):
                newstate = self.problem.domain.result(node.state, a)

                if newstate not in path_to_node:
                    newnode = MyNode(newstate, node,
                                     problem=self.problem,
                                     action=a)
                    lnewnodes.append(newnode)

            if lnewnodes == []:
                self.terminal += 1
            else:
                self.non_terminal += 1
            self.add_to_open(lnewnodes)

        self.solution = None
        self.solution_cost = None
        return None



    def bipolar_search(self):
        problem_f = self.problem
        problem_b = SearchProblem(
            self.problem.domain,
            self.problem.goal,
            self.problem.initial
        )

        root_f = MyNode(problem_f.initial, None, problem=problem_f, action=None)
        root_b = MyNode(problem_b.initial, None, problem=problem_b, action=None)

        open_f = [root_f]
        open_b = [root_b]

        visited_f = { root_f.state: [root_f] }
        visited_b = { root_b.state: [root_b] }

        self.terminal = 0
        self.non_terminal = 0
        self.solution = None
        self.solution_cost = None


        def init_hybrid_info(problem, root):
            return {
                "mode": "cost",
                "threshold": root.heuristic / 2
            }

        hybrid_f = init_hybrid_info(problem_f, root_f)
        hybrid_b = init_hybrid_info(problem_b, root_b)

        def add_nodes(open_list, new_nodes, hybrid_info):
            if self.strategy == 'breadth':
                open_list.extend(new_nodes)

            elif self.strategy == 'depth':
                open_list[0:0] = new_nodes

            elif self.strategy == 'hybrid':
                open_list.extend(new_nodes)

                for n in new_nodes:
                    if n.cost > hybrid_info["threshold"]:
                        hybrid_info["mode"] = "greedy"
                        break

                if hybrid_info["mode"] == "cost":
                    open_list.sort(
                        key=lambda nd: (nd.cost, nd.depth, str(nd.state))
                    )
                else:
                    open_list.sort(
                        key=lambda nd: (nd.heuristic, nd.depth, str(nd.state))
                    )

        def pop_next(open_list):
            if open_list == []:
                return None
            return open_list.pop(0)

        def get_path_list(node):
            return self.get_path(node)

        def build_solution(forward_node, backward_node):
            path_f = get_path_list(forward_node)
            path_b = get_path_list(backward_node)
            path_b_rev = list(reversed(path_b))

            full_path = path_f + path_b_rev[1:]

            total_cost = forward_node.cost + backward_node.cost

            if full_path[0] != self.problem.initial:
                full_path = list(reversed(full_path))

            return full_path, total_cost
        
        def pick_best(nodes_list):
            if self.strategy in ['breadth', 'depth']:
                return min(nodes_list, key=lambda n: n.depth)
            else:
                return min(nodes_list, key=lambda n: n.cost)

        def check_meeting(node, visited_other_side, open_self, open_other):
            st = node.state
            if st in visited_other_side:
                other_best = pick_best(visited_other_side[st])

                sol_path, sol_cost = build_solution(node, other_best)

                self.terminal += 2
                self.terminal += len(open_self)
                self.terminal += len(open_other)

                self.solution_cost = sol_cost
                self.solution = node

                return sol_path

            return None

        while open_f != [] and open_b != []:

            node_f = pop_next(open_f)
            if node_f is None:
                break

            path_f_cache = get_path_list(node_f)
            newnodes_f = []
            for a in problem_f.domain.actions(node_f.state):
                new_st = problem_f.domain.result(node_f.state, a)
                if new_st not in path_f_cache:
                    child = MyNode(new_st, node_f, problem=problem_f, action=a)
                    newnodes_f.append(child)

                    if new_st not in visited_f:
                        visited_f[new_st] = [child]
                    else:
                        visited_f[new_st].append(child)

            if newnodes_f == []:
                self.terminal += 1
            else:
                self.non_terminal += 1

            meet_path = check_meeting(node_f, visited_b, open_f, open_b)
            if meet_path is not None:
                return meet_path

            add_nodes(open_f, newnodes_f, hybrid_f)

            node_b = pop_next(open_b)
            if node_b is None:
                break

            path_b_cache = get_path_list(node_b)
            newnodes_b = []
            for a in problem_b.domain.actions(node_b.state):
                new_st = problem_b.domain.result(node_b.state, a)
                if new_st not in path_b_cache:
                    child = MyNode(new_st, node_b, problem=problem_b, action=a)
                    newnodes_b.append(child)

                    if new_st not in visited_b:
                        visited_b[new_st] = [child]
                    else:
                        visited_b[new_st].append(child)

            if newnodes_b == []:
                self.terminal += 1
            else:
                self.non_terminal += 1

            meet_path = check_meeting(node_b, visited_f, open_b, open_f)
            if meet_path is not None:
                return meet_path


            add_nodes(open_b, newnodes_b, hybrid_b)

        self.solution = None
        self.solution_cost = None
        return None



class MySTRIPS(STRIPS):

    def get_instanciations(self, op, state):
        def unify(precond, fact, assign_so_far):
            if type(precond) != type(fact):
                return None

            new_assign = dict(assign_so_far)

            for var_or_const, const_value in zip(precond.args, fact.args):
                if isinstance(var_or_const, str):
                    varname = var_or_const
                    if varname in new_assign:
                        if new_assign[varname] != const_value:
                            return None
                    else:
                        new_assign[varname] = const_value
                else:
                    if var_or_const != const_value:
                        return None

            return new_assign

        possible_assignments = [ {} ]
        for pc in op.pc:
            new_possible = []

            for fact in state:
                if type(fact) is not type(pc):
                    continue

                for partial in possible_assignments:
                    unif = unify(pc, fact, partial)
                    if unif is not None:
                        new_possible.append(unif)

            possible_assignments = new_possible

            if possible_assignments == []:
                break

        actions = []
        for assign in possible_assignments:
            argvalues = [ assign[var] for var in op.args ]

            action = op.instanciate(argvalues)

            if all(c in state for c in action.pc):
                actions.append(action)
        actions = sorted(actions, key=lambda a: str(a))
        return actions




