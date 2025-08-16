#!/usr/bin/env python3
"""测试retrieval系统"""

try:
    from retrieval_tool import search_image
    print("✅ 成功导入search_image")
    
    # 测试检索
    print("🔍 测试检索: 'modern villa'")
    result = search_image('modern villa')
    print(f"✅ 检索结果: {result}")
    
    # 测试更多查询
    queries = [
        "traditional building",
        "office building",
        "residential house"
    ]
    
    for query in queries:
        print(f"🔍 测试检索: '{query}'")
        result = search_image(query)
        print(f"   结果: {result}")
        
except Exception as e:
    print(f"❌ 错误: {e}")
    import traceback
    traceback.print_exc()