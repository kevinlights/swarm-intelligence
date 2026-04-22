#!/usr/bin/env python3
# 运行测试脚本

import subprocess
import sys
import os

# 获取测试目录路径
test_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.abspath(os.path.join(test_dir, '..'))

print(f"项目根目录: {project_root}")
print(f"测试目录: {test_dir}")
print("=" * 60)

# 获取所有测试文件
test_files = []
for file in os.listdir(test_dir):
    if file.startswith('test_') and file.endswith('.py') and file != 'run_tests.py':
        test_files.append(file)

print(f"找到 {len(test_files)} 个测试文件:")
for test_file in test_files:
    print(f"- {test_file}")
print("=" * 60)

# 运行所有测试
all_passed = True
test_results = []

for test_file in test_files:
    print(f"运行测试: {test_file}")
    print("=" * 60)
    
    result = subprocess.run(
        [sys.executable, os.path.join(test_dir, test_file)],
        cwd=project_root,
        capture_output=True,
        text=True
    )
    
    print("测试输出:")
    print(result.stdout)
    
    if result.stderr:
        print("错误输出:")
        print(result.stderr)
    
    passed = result.returncode == 0
    test_results.append((test_file, passed))
    all_passed = all_passed and passed
    
    print("=" * 60)
    print(f"测试退出码: {result.returncode}")
    print(f"测试结果: {'通过' if passed else '失败'}")
    print("=" * 60)

# 汇总结果
print("测试结果汇总:")
print("=" * 60)
for test_file, passed in test_results:
    print(f"{test_file}: {'通过' if passed else '失败'}")

print("=" * 60)
print(f"总测试数: {len(test_results)}")
print(f"通过测试数: {sum(1 for _, passed in test_results if passed)}")
print(f"失败测试数: {sum(1 for _, passed in test_results if not passed)}")
print(f"总体结果: {'全部通过' if all_passed else '存在失败'}")
print("=" * 60)
print("测试运行完成！")
