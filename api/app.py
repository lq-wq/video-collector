#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
视频采集 API 服务
提供 RESTful API 接口用于管理视频采集任务
"""

import json
import os
from datetime import datetime
from typing import List, Dict, Any, Optional
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import sys

# 添加父目录到路径以导入采集器
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from scripts.collector import VideoCollector

app = Flask(__name__)
CORS(app)  # 允许跨域请求

# 初始化采集器
CONFIG_PATH = os.path.join(os.path.dirname(__file__), '..', 'config', 'videos.json')
collector = VideoCollector(CONFIG_PATH)


@app.route('/')
def index():
    """API 首页 - 返回接口文档"""
    return jsonify({
        'service': '视频采集 API',
        'version': '1.0.0',
        'endpoints': {
            '/': 'API 文档（当前页面）',
            '/api/videos': {
                'methods': ['GET', 'POST'],
                'description': '获取/添加视频列表'
            },
            '/api/videos/<int:id>': {
                'methods': ['GET', 'DELETE'],
                'description': '获取/删除单个视频'
            },
            '/api/collect': {
                'methods': ['POST'],
                'description': '触发视频采集任务'
            },
            '/api/results': {
                'methods': ['GET'],
                'description': '获取最近采集结果'
            },
            '/api/stats': {
                'methods': ['GET'],
                'description': '获取统计信息'
            }
        },
        'documentation': 'https://github.com/yourusername/video-collector#readme'
    })


@app.route('/api/videos', methods=['GET'])
def get_videos():
    """获取所有视频列表"""
    try:
        videos = collector.list_videos()
        return jsonify({
            'success': True,
            'count': len(videos),
            'data': videos
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/videos', methods=['POST'])
def add_video():
    """添加新视频"""
    try:
        data = request.get_json()
        
        if not data or 'url' not in data:
            return jsonify({
                'success': False,
                'error': '缺少必要参数: url'
            }), 400
        
        name = data.get('name', f"视频_{datetime.now().strftime('%H%M%S')}")
        url = data['url']
        source = data.get('source', '')
        tags = data.get('tags', [])
        
        result = collector.add_video(name, url, source, tags)
        
        if result['success']:
            return jsonify(result), 201
        else:
            return jsonify(result), 400
            
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/videos/<int:video_id>', methods=['GET'])
def get_video(video_id):
    """获取单个视频详情"""
    try:
        videos = collector.list_videos()
        video = next((v for v in videos if v.get('id') == video_id), None)
        
        if video:
            return jsonify({'success': True, 'data': video})
        else:
            return jsonify({'success': False, 'error': '视频未找到'}), 404
            
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/videos/<int:video_id>', methods=['DELETE'])
def delete_video(video_id):
    """删除视频"""
    try:
        result = collector.remove_video(video_id)
        
        if result['success']:
            return jsonify(result)
        else:
            return jsonify(result), 404
            
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/collect', methods=['POST'])
def trigger_collection():
    """触发视频采集任务"""
    try:
        # 异步执行采集任务
        import threading
        thread = threading.Thread(target=collector.collect_all)
        thread.start()
        
        return jsonify({
            'success': True,
            'message': '采集任务已启动',
            'started_at': datetime.now().isoformat()
        }), 202
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/results', methods=['GET'])
def get_results():
    """获取最近的采集结果"""
    try:
        data_dir = os.path.join(os.path.dirname(__file__), '..', 'data')
        
        if not os.path.exists(data_dir):
            return jsonify({
                'success': True,
                'count': 0,
                'data': []
            })
        
        # 获取最新的结果文件
        result_files = sorted(
            [f for f in os.listdir(data_dir) if f.startswith('collection_')],
            reverse=True
        )
        
        if not result_files:
            return jsonify({
                'success': True,
                'count': 0,
                'data': []
            })
        
        # 读取最新结果
        latest_file = os.path.join(data_dir, result_files[0])
        with open(latest_file, 'r', encoding='utf-8') as f:
            results = json.load(f)
        
        return jsonify({
            'success': True,
            'file': result_files[0],
            'data': results
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/stats', methods=['GET'])
def get_stats():
    """获取统计信息"""
    try:
        videos = collector.list_videos()
        
        stats = {
            'total_videos': len(videos),
            'enabled_videos': len([v for v in videos if v.get('enabled', True)]),
            'disabled_videos': len([v for v in videos if not v.get('enabled, True')]),
            'sources': list(set(v.get('source', '') for v in videos if v.get('source'))),
            'last_collection': None,
            'config': collector.config.get('settings', {})
        }
        
        # 获取最后采集时间
        data_dir = os.path.join(os.path.dirname(__file__), '..', 'data')
        if os.path.exists(data_dir):
            result_files = sorted([f for f in os.listdir(data_dir) if f.startswith('collection_')])
            if result_files:
                stats['last_collection'] = result_files[-1].replace('collection_', '').replace('.json', '')
        
        return jsonify({'success': True, 'data': stats})
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.errorhandler(404)
def not_found(error):
    """404 错误处理"""
    return jsonify({
        'success': False,
        'error': '接口不存在',
        'available_endpoints': [
            '/',
            '/api/videos',
            '/api/videos/<id>',
            '/api/collect',
            '/api/results',
            '/api/stats'
        ]
    }), 404


@app.errorhandler(500)
def internal_error(error):
    """500 错误处理"""
    return jsonify({
        'success': False,
        'error': '服务器内部错误'
    }), 500


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('FLASK_DEBUG', 'false').lower() == 'true'
    
    print("=" * 50)
    print("🎬 视频采集 API 服务启动")
    print(f"   访问地址: http://localhost:{port}")
    print(f"   API 文档: http://localhost:{port}/")
    print("=" * 50)
    
    app.run(host='0.0.0.0', port=port, debug=debug)
