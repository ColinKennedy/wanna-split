class PackageCache(object):

    def get_cached_root(self, variant: Variant) -> str | None:
        path = self._get_hash_path(variant)
        if not os.path.exists(path):
            status, rootpath = (self.VARIANT_NOT_FOUND, '')
        else:
            handle_dict = variant.handle.to_dict()
            for name in os.listdir(path):
                if name.endswith('.json'):
                    incname = os.path.splitext(name)[0]
                    json_path = os.path.join(path, name)
                    rootpath = os.path.join(path, incname)
                    copying_filepath = os.path.join(path, '.copying-' + incname)
                    try:
                        with open(json_path) as f:
                            data = json.loads(f.read())
                    except IOError as error:
                        if error.errno == errno.ENOENT:
                            continue
                        else:
                            raise
                    if data.get('handle') == handle_dict:
                        if os.path.exists(copying_filepath):
                            try:
                                st = os.stat(copying_filepath)
                                secs = time.time() - st.st_mtime
                                if secs > self._COPYING_TIME_MAX:
                                    status, rootpath = (self.VARIANT_COPY_STALLED, rootpath)
                                    break
                            except:
                                pass
                            status, rootpath = (self.VARIANT_COPYING, rootpath)
                            break
                        else:
                            status, rootpath = (self.VARIANT_FOUND, rootpath)
                            break
            else:
                status, rootpath = (self.VARIANT_NOT_FOUND, '')
        if status != self.VARIANT_FOUND:
            return None
        json_filepath = rootpath + '.json'
        try:
            os.utime(json_filepath, None)
        except OSError as e:
            if e.errno == errno.ENOENT:
                return None
            else:
                raise
        return rootpath
