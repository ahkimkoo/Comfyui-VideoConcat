"""
ComfyUI 视频批处理插件基础使用示例

这个示例展示了如何使用 BatchFilename 和 VideoConcat 节点
来构建视频文件列表并合并多个视频文件。
"""

import os
import sys
import tempfile
from pathlib import Path

# 添加项目根目录到 Python 路径（用于示例运行）
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from nodes.batch_filename import BatchFilename
from nodes.video_concat import VideoConcat


def create_mock_video_files():
    """创建模拟视频文件用于演示"""
    temp_dir = tempfile.mkdtemp()
    video_files = []
    
    # 创建3个模拟视频文件
    for i in range(3):
        video_path = os.path.join(temp_dir, f"sample_video_{i+1}.mp4")
        with open(video_path, 'w') as f:
            f.write(f"Mock video content for video {i+1}")
        video_files.append(video_path)
    
    print(f"创建了 {len(video_files)} 个模拟视频文件:")
    for video in video_files:
        print(f"  - {video}")
    
    return video_files, temp_dir


def example_batch_filename_usage():
    """BatchFilename 节点使用示例"""
    print("\n=== BatchFilename 节点使用示例 ===")
    
    # 创建模拟视频文件
    video_files, temp_dir = create_mock_video_files()
    
    try:
        # 初始化 BatchFilename 节点
        batch_node = BatchFilename()
        
        # 构建文件列表
        file_list = None
        
        print("\n逐步构建文件列表:")
        for i, video_file in enumerate(video_files):
            print(f"\n步骤 {i+1}: 添加文件 {os.path.basename(video_file)}")
            
            # 添加文件到列表
            result = batch_node.process_file(video_file, file_list)
            file_list = result[0]
            
            print(f"当前列表长度: {len(file_list)}")
            print(f"当前文件列表:")
            for j, file_path in enumerate(file_list):
                print(f"  {j+1}. {os.path.basename(file_path)}")
        
        print(f"\n最终文件列表包含 {len(file_list)} 个文件")
        
        return file_list
        
    finally:
        # 清理临时文件
        import shutil
        try:
            shutil.rmtree(temp_dir)
        except:
            pass


def example_video_concat_usage(file_list):
    """VideoConcat 节点使用示例"""
    print("\n=== VideoConcat 节点使用示例 ===")
    
    # 初始化 VideoConcat 节点
    concat_node = VideoConcat()
    
    # 设置合并参数
    config_params = {
        "frame_rate": 30.0,
        "output_format": "mp4",
        "video_codec": "libx264",
        "audio_codec": "aac",
        "video_quality": "medium",
        "audio_bitrate": "128k",
        "output_filename": "merged_video_example"
    }
    
    print("\n合并配置:")
    for key, value in config_params.items():
        print(f"  {key}: {value}")
    
    try:
        # 执行视频合并（使用模拟处理器）
        print("\n开始合并视频...")
        
        # 注意：这里会因为没有真实的 FFmpeg 而失败，但演示了调用方式
        video_path, video_info = concat_node.concat_videos(
            file_list=file_list,
            **config_params
        )
        
        print("合并完成!")
        print(f"输出路径: {video_path}")
        print(f"视频信息:\n{video_info}")
        
    except Exception as e:
        print(f"合并过程中发生错误: {e}")
        print("这是正常的，因为示例使用模拟文件而不是真实视频文件")


def example_comfyui_workflow_simulation():
    """模拟 ComfyUI 工作流程"""
    print("\n=== ComfyUI 工作流程模拟 ===")
    
    # 模拟 ComfyUI 节点执行环境
    class MockComfyUINode:
        def __init__(self, node_class):
            self.node = node_class()
            self.inputs = {}
            self.outputs = {}
        
        def set_input(self, name, value):
            self.inputs[name] = value
        
        def execute(self):
            if hasattr(self.node, 'process_file'):
                # BatchFilename 节点
                result = self.node.process_file(
                    self.inputs.get('file', ''),
                    self.inputs.get('file_list', None)
                )
                self.outputs['file_list'] = result[0]
            elif hasattr(self.node, 'concat_videos'):
                # VideoConcat 节点
                result = self.node.concat_videos(
                    file_list=self.inputs.get('file_list', []),
                    frame_rate=self.inputs.get('frame_rate', 30.0),
                    output_format=self.inputs.get('output_format', 'mp4'),
                    video_codec=self.inputs.get('video_codec', 'libx264'),
                    audio_codec=self.inputs.get('audio_codec', 'aac'),
                    video_quality=self.inputs.get('video_quality', 'medium')
                )
                self.outputs['video_path'] = result[0]
                self.outputs['video_info'] = result[1]
        
        def get_output(self, name):
            return self.outputs.get(name)
    
    # 创建模拟视频文件
    video_files, temp_dir = create_mock_video_files()
    
    try:
        # 创建节点实例
        batch_nodes = [MockComfyUINode(BatchFilename) for _ in range(len(video_files))]
        concat_node = MockComfyUINode(VideoConcat)
        
        # 模拟节点连接和执行
        print("\n模拟 ComfyUI 节点执行:")
        
        # 第一个 BatchFilename 节点
        batch_nodes[0].set_input('file', video_files[0])
        batch_nodes[0].set_input('file_list', None)
        batch_nodes[0].execute()
        
        current_list = batch_nodes[0].get_output('file_list')
        print(f"节点 1 输出: {len(current_list)} 个文件")
        
        # 后续 BatchFilename 节点
        for i in range(1, len(video_files)):
            batch_nodes[i].set_input('file', video_files[i])
            batch_nodes[i].set_input('file_list', current_list)
            batch_nodes[i].execute()
            
            current_list = batch_nodes[i].get_output('file_list')
            print(f"节点 {i+1} 输出: {len(current_list)} 个文件")
        
        # VideoConcat 节点
        concat_node.set_input('file_list', current_list)
        concat_node.set_input('frame_rate', 25.0)
        concat_node.set_input('output_format', 'avi')
        concat_node.set_input('video_codec', 'libx264')
        
        try:
            concat_node.execute()
            video_path = concat_node.get_output('video_path')
            video_info = concat_node.get_output('video_info')
            
            print(f"\n合并节点输出:")
            print(f"视频路径: {video_path}")
            print(f"视频信息: {video_info}")
            
        except Exception as e:
            print(f"\n合并节点执行失败: {e}")
            print("这是预期的，因为使用的是模拟文件")
    
    finally:
        # 清理临时文件
        import shutil
        try:
            shutil.rmtree(temp_dir)
        except:
            pass


def example_error_handling():
    """错误处理示例"""
    print("\n=== 错误处理示例 ===")
    
    batch_node = BatchFilename()
    concat_node = VideoConcat()
    
    # 测试无效输入处理
    print("\n1. 测试无效文件路径:")
    try:
        result = batch_node.process_file("", [])
    except ValueError as e:
        print(f"   捕获到预期错误: {e}")
    
    print("\n2. 测试空文件列表:")
    try:
        result = concat_node.concat_videos(
            file_list=[],
            frame_rate=30.0,
            output_format="mp4"
        )
        print(f"   处理结果: {result[1]}")
    except Exception as e:
        print(f"   错误信息: {e}")
    
    print("\n3. 测试不存在的文件:")
    try:
        result = concat_node.concat_videos(
            file_list=["/non/existent/file.mp4"],
            frame_rate=30.0,
            output_format="mp4"
        )
        print(f"   处理结果: {result[1]}")
    except Exception as e:
        print(f"   错误信息: {e}")


if __name__ == "__main__":
    print("ComfyUI 视频批处理插件使用示例")
    print("=" * 50)
    
    # 运行示例
    file_list = example_batch_filename_usage()
    example_video_concat_usage(file_list)
    example_comfyui_workflow_simulation()
    example_error_handling()
    
    print("\n示例演示完成!")
    print("请参考代码注释了解具体的使用方法。")