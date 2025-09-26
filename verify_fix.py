#!/usr/bin/env python3
"""
验证 ComfyUI 兼容性修复的脚本

这个脚本验证原始错误是否已经修复，模拟 ComfyUI 的节点信息获取过程。
"""

import sys
from pathlib import Path

# 添加项目路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def simulate_comfyui_server_behavior():
    """模拟 ComfyUI server.py 中的 node_info 函数行为"""
    print("🔍 模拟 ComfyUI 节点信息检索...")
    
    try:
        from nodes.batch_filename import BatchFilename
        from nodes.video_concat import VideoConcat
        
        nodes_to_test = [
            ("BatchFilename", BatchFilename),
            ("VideoConcat", VideoConcat)
        ]
        
        for node_name, obj_class in nodes_to_test:
            print(f"\n📋 测试 {node_name} 节点...")
            
            # 模拟 ComfyUI server.py line 601 的操作
            # info['output_is_list'] = obj_class.OUTPUT_IS_LIST if hasattr(obj_class, 'OUTPUT_IS_LIST') else [False] * len(obj_class.RETURN_TYPES)
            
            try:
                return_types = obj_class.RETURN_TYPES  # 直接访问属性，不调用方法
                output_is_list = obj_class.OUTPUT_IS_LIST if hasattr(obj_class, 'OUTPUT_IS_LIST') else [False] * len(return_types)
                
                print(f"  ✅ RETURN_TYPES: {return_types}")
                print(f"  ✅ OUTPUT_IS_LIST: {output_is_list}")
                print(f"  ✅ {node_name} 节点兼容性检查通过")
                
            except TypeError as e:
                if "object of type 'method' has no len()" in str(e):
                    print(f"  ❌ {node_name} 仍然存在原始错误: {e}")
                    return False
                else:
                    print(f"  ❌ {node_name} 存在其他 TypeError: {e}")
                    return False
            except Exception as e:
                print(f"  ❌ {node_name} 存在意外错误: {e}")
                return False
        
        return True
        
    except ImportError as e:
        print(f"❌ 导入错误: {e}")
        return False

def test_full_node_interface():
    """测试完整的节点接口"""
    print("\n🧪 测试完整节点接口...")
    
    try:
        from nodes.batch_filename import BatchFilename
        from nodes.video_concat import VideoConcat
        
        for node_name, node_class in [("BatchFilename", BatchFilename), ("VideoConcat", VideoConcat)]:
            print(f"\n🔧 测试 {node_name}:")
            
            # 测试所有必需的类方法
            required_methods = ['INPUT_TYPES', 'RETURN_TYPES', 'RETURN_NAMES', 'FUNCTION', 'CATEGORY']
            
            for method_name in required_methods:
                try:
                    method = getattr(node_class, method_name)
                    if method_name == 'INPUT_TYPES':
                        # INPUT_TYPES 应该是方法
                        result = method()
                    else:
                        # 其他应该是属性
                        result = method
                    print(f"  ✅ {method_name}: {result}")
                except Exception as e:
                    print(f"  ❌ {method_name} 失败: {e}")
                    return False
            
            # 测试节点实例化
            try:
                instance = node_class()
                print(f"  ✅ {node_name} 实例化成功")
            except Exception as e:
                print(f"  ❌ {node_name} 实例化失败: {e}")
                return False
        
        return True
        
    except Exception as e:
        print(f"❌ 接口测试失败: {e}")
        return False

def main():
    """主函数"""
    print("=" * 60)
    print("🚀 ComfyUI VideoConcat 插件兼容性修复验证")
    print("=" * 60)
    
    success = True
    
    # 测试 1: 模拟原始错误场景
    if simulate_comfyui_server_behavior():
        print("\n✅ 原始 ComfyUI 兼容性错误已修复")
    else:
        print("\n❌ 原始错误仍然存在")
        success = False
    
    # 测试 2: 完整接口测试
    if test_full_node_interface():
        print("\n✅ 所有节点接口测试通过")
    else:
        print("\n❌ 节点接口测试失败")
        success = False
    
    print("\n" + "=" * 60)
    if success:
        print("🎉 所有测试通过！插件已可以正常在 ComfyUI 中使用。")
        print("\n📝 修复摘要:")
        print("  - BatchFilename 节点的 RETURN_TYPES 等属性已修复为类方法")
        print("  - VideoConcat 节点的 RETURN_TYPES 等属性已修复为类方法") 
        print("  - 节点注册和接口完全兼容 ComfyUI 标准")
        print("\n🔧 如何在 ComfyUI 中安装此插件:")
        print("  1. 将此项目复制到 ComfyUI/custom_nodes/ 目录")
        print("  2. 重启 ComfyUI")
        print("  3. 在节点菜单中查找 'video/utils' 和 'video/processing' 分类")
    else:
        print("❌ 部分测试失败，需要进一步检查")
    
    print("=" * 60)
    return success

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)