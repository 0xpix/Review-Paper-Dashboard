from flask_caching import Cache

cache_config = {
    'CACHE_TYPE': 'filesystem',
    'CACHE_DIR': 'cache-directory',
    'CACHE_DEFAULT_TIMEOUT': 3600
}
cache = Cache(config=cache_config)
