class _ResolvePhase(_Common):

    def finalise(self) -> _ResolvePhase:
        assert self._is_solved()
        if not self._is_solved():
            g = None
        else:
            nodes = set()
            edges = set()
            scopes_by_name = dict(((x.package_name, x) for x in self.scopes))
            for package_scope in scopes_by_name.values():
                if package_scope.is_conflict:
                    continue
                nodes.add(package_scope.package_name)
                solved_variant = package_scope._get_solved_variant()
                if solved_variant:
                    for req in solved_variant.requires_list.requirements:
                        if not req.conflict:
                            edges.add((package_scope.package_name, req.name))
            g = digraph()
            g.add_nodes(nodes)
            for e in edges:
                g.add_edge(e)
        scopes = dict(((x.package_name, x) for x in self.scopes if not x.is_conflict))
        fam_cycle = find_cycle(g)
        if fam_cycle:
            cycle = []
            for fam in fam_cycle:
                scope = scopes[fam]
                variant = scope._get_solved_variant()
                stmt = VersionedObject.construct(fam, variant.version)
                cycle.append(stmt)
            phase = copy.copy(self)
            phase.scopes = scopes.values()
            phase.failure_reason = Cycle(cycle)
            phase.status = SolverStatus.cyclic
            return phase
        fams = [x.name for x in self.solver.request_list]
        node_list = fams
        access_ = accessibility(g)
        deps = dict(((k, set(v) - set([k])) for k, v in access_.items()))
        nodes = node_list + sorted(set(g.nodes()) - set(node_list))
        ordered_nodes = []
        while nodes:
            n_ = nodes[0]
            n_deps = deps.get(n_)
            if n_ in ordered_nodes or n_deps is None:
                nodes = nodes[1:]
                continue
            moved = False
            for i, n in enumerate(nodes[1:]):
                if n in n_deps:
                    nodes = [nodes[i + 1]] + nodes[:i + 1] + nodes[i + 2:]
                    moved = True
                    break
            if not moved:
                ordered_nodes.append(n_)
                nodes = nodes[1:]
        ordered_fams = ordered_nodes
        scopes_ = []
        for fam in ordered_fams:
            scope = scopes[fam]
            if not scope.is_conflict:
                scopes_.append(scope)
        phase = copy.copy(self)
        phase.scopes = scopes_
        return phase
