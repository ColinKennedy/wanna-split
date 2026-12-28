def get_dist_dependencies(name, recurse: bool=True):
    dist = importlib_metadata.Distribution.from_name(name)
    pkg_name = convert_name(dist.project_name)
    reqs = set()
    working = set([dist])
    depth = 0
    while working:
        deps = set()
        for distname in working:
            dist = importlib_metadata.Distribution.from_name(distname)
            pkg_name = convert_name(dist.project_name)
            reqs.add(pkg_name)
            for req in dist.requires():
                req_name = convert_name(req.project_name)
                if not req.specs:
                    reqs_ = [req_name]
                else:
                    req_strs = []
                    for spec in req.specs:
                        op, ver = spec
                        ver = convert_version(ver)
                        if op == '<':
                            r = '%s-0+<%s' % (req_name, ver)
                            req_strs.append(r)
                        elif op == '<=':
                            r = '%s-0+<%s|%s' % (req_name, ver, ver)
                            req_strs.append(r)
                        elif op == '==':
                            r = '%s-%s' % (req_name, ver)
                            req_strs.append(r)
                        elif op == '>=':
                            r = '%s-%s+' % (req_name, ver)
                            req_strs.append(r)
                        elif op == '>':
                            r1 = '%s-%s+' % (req_name, ver)
                            r2 = '!%s-%s' % (req_name, ver)
                            req_strs.append(r1)
                            req_strs.append(r2)
                        elif op == '!=':
                            r = '!%s-%s' % (req_name, ver)
                            req_strs.append(r)
                        else:
                            print("Warning: Can't understand op '%s', just depending on unversioned package..." % op, file=sys.stderr)
                            req_strs.append(req_name)
                    reqs_ = req_strs
                deps |= set((x.split('-', 1)[0] for x in reqs_ if not x.startswith('!')))
        working = deps - reqs
        depth += 1
        if not recurse and depth >= 2:
            break
    return reqs
