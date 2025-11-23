# query_cache.py - Fixed version
from functools import lru_cache
import json
import hashlib

def make_cache_key(tool_name, params):
    """Create a consistent cache key from tool name and params"""
    params_str = json.dumps(params, sort_keys=True)
    key = f"{tool_name}:{params_str}"
    return hashlib.md5(key.encode()).hexdigest()

# LRU cache for 100 most recent queries
@lru_cache(maxsize=100)
def cached_query(cache_key, tool_name, params_json):
    """Cache query results to avoid redundant Databricks calls"""
    from databricks_tools import query_stock_data, analyze_stock_performance, compare_stocks
    
    params = json.loads(params_json)
    
    print(f">>> 🔄 Cache MISS - Executing query: {tool_name}")
    print(f">>> Parameters: {params}")
    
    result = None
    
    if tool_name == "query_stock_data":
        result = query_stock_data(**params)
    elif tool_name == "analyze_stock_performance":
        result = analyze_stock_performance(**params)
    elif tool_name == "compare_stocks":
        result = compare_stocks(**params)
    else:
        result = {"error": f"Unknown tool: {tool_name}"}
    
    print(f">>> ✅ Query execution complete for {tool_name}")
    
    return json.dumps(result)

def get_cached_result(tool_name, params):
    """Get cached result or execute query"""
    cache_key = make_cache_key(tool_name, params)
    params_json = json.dumps(params, sort_keys=True)
    
    # Check cache stats
    cache_info = cached_query.cache_info()
    print(f">>> 📊 Cache stats - Hits: {cache_info.hits}, Misses: {cache_info.misses}")
    
    # This is the ONLY place the query should execute
    result_json = cached_query(cache_key, tool_name, params_json)
    result = json.loads(result_json)
    
    # Log if this was a cache hit
    new_cache_info = cached_query.cache_info()
    if new_cache_info.hits > cache_info.hits:
        print(f">>> 🟢 Cache HIT - Result served from cache")
    
    return result

def clear_cache():
    """Clear all cached queries"""
    cached_query.cache_clear()
    print(">>> 🗑️  Cache cleared")