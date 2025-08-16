#!/usr/bin/env python3
import sys
from retrieval_tool import search_image

def main():
    if len(sys.argv) > 1:
        # 命令行模式
        query = " ".join(sys.argv[1:])
        result = search_image(query)
        print(f"查询: {query}")
        print(f"结果: {result}")
    else:
        # 交互模式
        print("图像检索测试 (输入 'q' 退出)")
        while True:
            query = input("查询> ").strip()
            if query.lower() in ['q', 'quit']:
                break
            if query:
                result = search_image(query)
                print(f"结果: {result}")

if __name__ == "__main__":
    main() 