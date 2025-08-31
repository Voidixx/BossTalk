import threading
import time
import logging
from collections import deque

logger = logging.getLogger(__name__)

class AudioQueue:
    def __init__(self):
        """Initialize audio queue for sequential playback"""
        self.queue = deque()
        self.completed_items = []
        self.failed_items = []
        self.current_item = None
        self.lock = threading.Lock()
        self.processing = False

    def add_message(self, message_data):
        """Add a message to the audio generation queue"""
        with self.lock:
            message_data['timestamp'] = time.time()
            message_data['status'] = 'queued'
            self.queue.append(message_data)
            logger.info(f"Added message to queue: {message_data['response'][:50]}...")

    def get_next_item(self):
        """Get the next item from the queue for processing"""
        with self.lock:
            if self.queue and not self.processing:
                self.processing = True
                self.current_item = self.queue.popleft()
                self.current_item['status'] = 'processing'
                self.current_item['processing_start'] = time.time()
                return self.current_item
            return None

    def mark_item_completed(self, filename):
        """Mark an item as completed"""
        with self.lock:
            if self.current_item and self.current_item['filename'] == filename:
                self.current_item['status'] = 'completed'
                self.current_item['completed_time'] = time.time()
                self.completed_items.append(self.current_item)
                self.current_item = None
                self.processing = False
                logger.info(f"Item completed: {filename}")

    def mark_item_failed(self, filename):
        """Mark an item as failed"""
        with self.lock:
            if self.current_item and self.current_item['filename'] == filename:
                self.current_item['status'] = 'failed'
                self.current_item['failed_time'] = time.time()
                self.failed_items.append(self.current_item)
                self.current_item = None
                self.processing = False
                logger.error(f"Item failed: {filename}")

    def get_queue_size(self):
        """Get current queue size"""
        with self.lock:
            return len(self.queue)

    def get_current_playing(self):
        """Get currently processing item"""
        with self.lock:
            if self.current_item:
                return {
                    'filename': self.current_item['filename'],
                    'response': self.current_item['response'],
                    'username': self.current_item['username'],
                    'processing_time': time.time() - self.current_item.get('processing_start', time.time())
                }
            return None

    def is_processing(self):
        """Check if queue is currently processing an item"""
        with self.lock:
            return self.processing

    def get_queue_status(self):
        """Get detailed queue status"""
        with self.lock:
            return {
                'queued': len(self.queue),
                'processing': 1 if self.processing else 0,
                'completed': len(self.completed_items),
                'failed': len(self.failed_items),
                'current_item': self.get_current_playing(),
                'next_items': [
                    {
                        'response': item['response'][:30] + '...',
                        'username': item['username']
                    } for item in list(self.queue)[:3]
                ]
            }

    def clear_queue(self):
        """Clear all queued items (emergency stop)"""
        with self.lock:
            cleared_count = len(self.queue)
            self.queue.clear()
            logger.info(f"Cleared {cleared_count} items from queue")
            return cleared_count

    def get_recent_completed(self, limit=5):
        """Get recently completed items"""
        with self.lock:
            return self.completed_items[-limit:] if self.completed_items else []

    def get_processing_time_stats(self):
        """Get statistics about processing times"""
        with self.lock:
            if not self.completed_items:
                return None
            
            processing_times = []
            for item in self.completed_items:
                if 'processing_start' in item and 'completed_time' in item:
                    duration = item['completed_time'] - item['processing_start']
                    processing_times.append(duration)
            
            if processing_times:
                return {
                    'average': sum(processing_times) / len(processing_times),
                    'min': min(processing_times),
                    'max': max(processing_times),
                    'total_processed': len(processing_times)
                }
            
            return None
