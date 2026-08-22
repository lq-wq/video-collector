#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
视频采集脚本
功能：从配置的视频地址列表中采集视频信息
"""

import json
import os
import requests
from datetime import datetime
from typing import List, Dict, Any
import logging

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class VideoCollector:
    """视频采集器"""
    
    def __init__(self, config_path: str = None):
        """
        初始化采集器
        
        Args:
            config_path: 配置文件路径
        """
        if config_path is None:
            config_path = os.path.join(os.path.dirname(__file__), '..', 'config', 'videos.json')
        
        self.config_path = config_path
        self.config = self._load_config()
        self.results: List[Dict[str, Any]] = []
    
    def _load_config(self) -> Dict:
        """加载配置文件"""
        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"加载配置文件失败: {e}")
            return {"videos": [], "settings": {}}
    
    def _save_config(self):
        """保存配置文件"""
        try:
            with open(self.config_path, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error(f"保存配置文件失败: {e}")
    
    def get_video_info(self, url: str) -> Dict[str, Any]:
        """
        获取视频信息
        
        Args:
            url: 视频URL
            
        Returns:
            视频信息字典
        """
        result = {
            'url': url,
            'status': 'unknown',
            'title': '',
            'duration': '',
            'size': '',
            'format': '',
            'collected_at': datetime.now().isoformat(),
            'error': None
        }
        
        try:
            # 发送HEAD请求获取基本信息
            response = requests.head(
                url,
                timeout=self.config.get('settings', {}).get('timeout', 30),
                allow_redirects=True
            )
            
            result['status'] = 'accessible' if response.status_code == 200 else f'error_{response.status_code}'
            result['size'] = response.headers.get('Content-Length', 'unknown')
            content_type = response.headers.get('Content-Type', '')
            result['format'] = content_type.split('/')[-1] if '/' in content_type else content_type
            
            logger.info(f"成功获取视频信息: {url}")
            
        except requests.exceptions.Timeout:
            result['status'] = 'timeout'
            result['error'] = '请求超时'
            logger.warning(f"获取视频信息超时: {url}")
        except requests.exceptions.RequestException as e:
            result['status'] = 'error'
            result['error'] = str(e)
            logger.error(f"获取视频信息失败: {url}, 错误: {e}")
        
        return result
    
    def collect_all(self) -> List[Dict[str, Any]]:
        """
        采集所有启用的视频
        
        Returns:
            采集结果列表
        """
        videos = self.config.get('videos', [])
        enabled_videos = [v for v in videos if v.get('enabled', True)]
        
        logger.info(f"开始采集 {len(enabled_videos)} 个视频...")
        
        self.results = []
        for video in enabled_videos:
            video_info = self.get_video_info(video['url'])
            video_info.update({
                'id': video.get('id'),
                'name': video.get('name'),
                'source': video.get('source'),
                'tags': video.get('tags', [])
            })
            self.results.append(video_info)
        
        # 保存采集结果
        self._save_results()
        
        logger.info(f"采集完成，共处理 {len(self.results)} 个视频")
        return self.results
    
    def _save_results(self):
        """保存采集结果"""
        results_dir = os.path.join(os.path.dirname(__file__), '..', 'data')
        os.makedirs(results_dir, exist_ok=True)
        
        results_file = os.path.join(results_dir, f"collection_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json")
        
        try:
            with open(results_file, 'w', encoding='utf-8') as f:
                json.dump({
                    'collected_at': datetime.now().isoformat(),
                    'total_count': len(self.results),
                    'success_count': len([r for r in self.results if r['status'] == 'accessible']),
                    'results': self.results
                }, f, ensure_ascii=False, indent=2)
            
            logger.info(f"采集结果已保存到: {results_file}")
        except Exception as e:
            logger.error(f"保存采集结果失败: {e}")
    
    def add_video(self, name: str, url: str, source: str = '', tags: List[str] = None) -> Dict:
        """
        添加新视频到配置
        
        Args:
            name: 视频名称
            url: 视频地址
            source: 来源
            tags: 标签列表
            
        Returns:
            添加结果
        """
        videos = self.config.setdefault('videos', [])
        
        new_id = max([v.get('id', 0) for v in videos], default=0) + 1
        
        new_video = {
            'id': new_id,
            'name': name,
            'url': url,
            'source': source,
            'enabled': True,
            'added_date': datetime.now().strftime('%Y-%m-%d'),
            'tags': tags or []
        }
        
        videos.append(new_video)
        self._save_config()
        
        logger.info(f"添加新视频: {name} ({url})")
        
        return {'success': True, 'video': new_video}
    
    def remove_video(self, video_id: int) -> Dict:
        """
        移除视频
        
        Args:
            video_id: 视频ID
            
        Returns:
            移除结果
        """
        videos = self.config.get('videos', [])
        original_count = len(videos)
        
        self.config['videos'] = [v for v in videos if v.get('id') != video_id]
        
        if len(self.config['videos']) < original_count:
            self._save_config()
            logger.info(f"移除视频 ID: {video_id}")
            return {'success': True, 'message': f'视频 {video_id} 已移除'}
        else:
            return {'success': False, 'message': f'未找到视频 {video_id}'}
    
    def list_videos(self) -> List[Dict]:
        """列出所有视频"""
        return self.config.get('videos', [])


def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description='视频采集工具')
    parser.add_argument('--config', '-c', help='配置文件路径')
    parser.add_argument('--add', '-a', nargs=2, metavar=('NAME', 'URL'), help='添加新视频')
    parser.add_argument('--remove', '-r', type=int, help='移除视频ID')
    parser.add_argument('--list', '-l', action='store_true', help='列出所有视频')
    parser.add_argument('--collect', action='store_true', help='执行采集')
    
    args = parser.parse_args()
    
    collector = VideoCollector(args.config)
    
    if args.add:
        name, url = args.add
        result = collector.add_video(name, url)
        print(json.dumps(result, ensure_ascii=False, indent=2))
    
    elif args.remove is not None:
        result = collector.remove_video(args.remove)
        print(json.dumps(result, ensure_ascii=False, indent=2))
    
    elif args.list:
        videos = collector.list_videos()
        print(json.dumps(videos, ensure_ascii=False, indent=2))
    
    elif args.collect:
        results = collector.collect_all()
        print(json.dumps(results, ensure_ascii=False, indent=2))
    
    else:
        parser.print_help()


if __name__ == '__main__':
    main()
