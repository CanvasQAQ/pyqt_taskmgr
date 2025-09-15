import gc
import psutil
import os

def check_memory_usage():
    """检查内存使用情况的工具函数"""
    process = psutil.Process(os.getpid())
    memory_mb = process.memory_info().rss / 1024 / 1024
    return memory_mb

# 示例：为什么 del 不会立即释放内存
class LargeObject:
    def __init__(self, size=1000000):
        self.data = [i for i in range(size)]

# 测试
print(f"初始内存: {check_memory_usage():.2f} MB")

# 创建大对象
large_obj = LargeObject(5000000)  # 500万个元素
print(f"创建对象后: {check_memory_usage():.2f} MB")

# 删除对象
del large_obj
print(f"删除对象后: {check_memory_usage():.2f} MB")  # 可能不会立即下降

# 强制垃圾回收
gc.collect()
print(f"垃圾回收后: {check_memory_usage():.2f} MB")  # 现在应该下降了
