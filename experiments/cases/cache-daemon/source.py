class PackageCache(object):

    def _run_caching_operation(self, wait_for_copying: bool=True):
        logger = logging.getLogger('rez-pkg-cache')
        logging_conf = os.getenv('REZ_LOGGING_CONF')
        if logging_conf:
            logging.config.fileConfig(logging_conf, disable_existing_loggers=False)
        else:
            logger.setLevel(logging.INFO)
            logger.propagate = False
            logfilepath = os.path.join(self._log_dir, time.strftime('%Y-%m-%d.log'))
            handler1 = logging.FileHandler(logfilepath)
            handler2 = ColorizedStreamHandler()
            formatter = logging.Formatter('%(name)s %(asctime)s PID-%(process)d %(levelname)s %(message)s')
            for h in (handler1, handler2):
                h.setFormatter(formatter)
                logger.addHandler(h)
            now = int(time.time())
            try:
                for name in os.listdir(self._log_dir):
                    filepath = os.path.join(self._log_dir, name)
                    st = os.stat(filepath)
                    age_secs = now - int(st.st_ctime)
                    age_days = age_secs / (3600 * 24)
                    if age_days > config.package_cache_log_days:
                        safe_remove(filepath)
            except:
                logger.exception('Failed to delete old logfiles')
        state = {'logger': logger}
        try:
            while True:
                step_logger = state['logger']
                if self.cache_near_full():
                    step_logger.info(f'Cache storage has reached the configured threshold of {config.package_cache_space_buffer / 1024 ** 2:.2f}MB, caching will now stop.')
                    keep_running = False
                else:
                    pending_filenames = set(os.listdir(self._pending_dir))
                    if not wait_for_copying:
                        pending_filenames -= set(state.get('copying', set()))
                    if not pending_filenames:
                        keep_running = False
                    else:
                        i = random.randint(0, len(pending_filenames) - 1)
                        filename = list(pending_filenames)[i]
                        filepath = os.path.join(self._pending_dir, filename)
                        try:
                            with open(filepath) as f:
                                variant_handle_dict = json.loads(f.read())
                        except IOError as e:
                            if not e.errno == errno.ENOENT:
                                raise
                            keep_running = True
                        else:
                            variant = get_variant(variant_handle_dict)
                            variant_root = getattr(variant, 'root')
                            if not self.variant_meets_space_requirements(variant_root):
                                step_logger.info(f'Variant {variant_root} is too big to be cached due to remaining cache space.')
                                safe_remove(filepath)
                                keep_running = True
                            else:
                                step_logger.info('Started caching of variant %s...', variant.uri)
                                t = time.time()
                                try:
                                    rootpath, status = self.add_variant(variant, wait_for_copying=wait_for_copying, logger=step_logger)
                                except PackageCacheError as e:
                                    step_logger.warning(str(e))
                                    safe_remove(filepath)
                                    keep_running = True
                                except Exception:
                                    step_logger.exception('Failed to add variant to the cache')
                                    safe_remove(filepath)
                                    keep_running = True
                                else:
                                    secs = time.time() - t
                                    if status == self.VARIANT_FOUND:
                                        step_logger.info('Variant was already cached at %s', rootpath)
                                    elif status == self.VARIANT_COPYING:
                                        step_logger.info('Variant is already being copied to %s', rootpath)
                                    elif status == self.VARIANT_COPY_STALLED:
                                        step_logger.info('Variant is stalled copying to %s', rootpath)
                                    else:
                                        step_logger.info('Cached variant to %s in %g seconds', rootpath, secs)
                                    if status == self.VARIANT_COPYING:
                                        state.setdefault('copying', set()).add(filename)
                                    else:
                                        safe_remove(filepath)
                                    keep_running = True
                if not keep_running:
                    break
        except Exception:
            logger.exception('An error occurred while adding variants to the cache')
            raise
        if config.package_cache_clean_limit > 0:
            try:
                self.clean(time_limit=config.package_cache_clean_limit)
            except Exception:
                logger.exception('An error occurred while cleaning the cache')
