"""
💬 CHAT PARSER - Extract & parse chat content (GPT, Grok, etc)
Single Responsibility: Parse chat messages, extract code, links, metadata
"""

import re
from typing import Dict, List, Any, Optional
from datetime import datetime


class ChatParser:
    """Parses chat messages and extracts structured content"""

    def __init__(self):
        self.code_pattern = r'```(?:[\w\-]+)?\n(.*?)```'
        self.url_pattern = r'https?://[^\s\)]+|www\.[^\s\)]+'
        self.timestamp_pattern = r'(\d{1,2}:\d{2}\s*(?:AM|PM|am|pm)?|Today|Yesterday)'

    def parse_message(self, message: str, sender: str = "user", timestamp: Optional[str] = None) -> Dict[str, Any]:
        """
        Parse single message into structured format
        
        Returns:
            {
                'timestamp': ISO datetime,
                'sender': str,
                'text': cleaned text,
                'code_blocks': [...],
                'links': [...],
                'language': detected language,
                'length': word count,
                'has_code': bool,
                'raw': original message
            }
        """
        parsed = {
            'timestamp': timestamp or datetime.now().isoformat(),
            'sender': sender,
            'text': self._clean_text(message),
            'code_blocks': self._extract_code(message),
            'links': self._extract_links(message),
            'language': self._detect_language(message),
            'length': len(message.split()),
            'has_code': bool(self._extract_code(message)),
            'raw': message
        }
        return parsed

    def parse_chat_history(self, messages: List[Dict], chat_title: str = "Untitled") -> Dict[str, Any]:
        """
        Parse full chat history into archivable format
        
        Returns organized chat structure
        """
        parsed_messages = []
        all_links = []
        all_code = []
        
        for msg in messages:
            parsed = self.parse_message(
                msg.get('text', ''),
                sender=msg.get('sender', 'unknown'),
                timestamp=msg.get('timestamp')
            )
            parsed_messages.append(parsed)
            all_links.extend(parsed['links'])
            all_code.extend(parsed['code_blocks'])
        
        return {
            'metadata': {
                'title': chat_title,
                'created': datetime.now().isoformat(),
                'message_count': len(messages),
                'total_words': sum(m['length'] for m in parsed_messages),
                'has_code': len(all_code) > 0,
                'has_links': len(all_links) > 0
            },
            'messages': parsed_messages,
            'summary': self._generate_summary(parsed_messages),
            'links': self._deduplicate_links(all_links),
            'code_blocks': all_code,
            'topics': self._extract_topics(parsed_messages)
        }

    def categorize_content(self, parsed_history: Dict) -> Dict[str, List]:
        """
        Categorize chat content by topic/type
        
        Returns:
            {
                'code': [code blocks],
                'links': [links],
                'questions': [messages with ?],
                'explanations': [long messages],
                'code_topics': {Python: [...], JavaScript: [...]},
                ...
            }
        """
        categories = {
            'code': parsed_history.get('code_blocks', []),
            'links': parsed_history.get('links', []),
            'questions': [],
            'explanations': [],
            'code_topics': {},
            'by_sender': {},
        }

        for msg in parsed_history.get('messages', []):
            # Questions
            if '?' in msg['text']:
                categories['questions'].append(msg)
            
            # Long explanations
            if msg['length'] > 50:
                categories['explanations'].append(msg)
            
            # By sender
            sender = msg['sender']
            if sender not in categories['by_sender']:
                categories['by_sender'][sender] = []
            categories['by_sender'][sender].append(msg)
            
            # Code by language
            if msg['code_blocks']:
                for code_block in msg['code_blocks']:
                    lang = code_block.get('language', 'unknown')
                    if lang not in categories['code_topics']:
                        categories['code_topics'][lang] = []
                    categories['code_topics'][lang].append(code_block)

        return categories

    def _extract_code(self, text: str) -> List[Dict[str, str]]:
        """Extract code blocks from text"""
        code_blocks = []
        
        # Markdown code blocks
        for match in re.finditer(self.code_pattern, text, re.DOTALL):
            code = match.group(1).strip()
            # Try to detect language
            first_line = code.split('\n')[0] if code else ''
            lang = self._detect_code_language(first_line, text[:match.start()])
            code_blocks.append({
                'code': code,
                'language': lang,
                'length': len(code.split('\n'))
            })
        
        return code_blocks

    def _extract_links(self, text: str) -> List[Dict[str, str]]:
        """Extract URLs from text"""
        links = []
        for match in re.finditer(self.url_pattern, text):
            url = match.group(0)
            links.append({
                'url': url,
                'type': self._classify_url(url)
            })
        return links

    def _clean_text(self, text: str) -> str:
        """Remove code blocks and normalize text"""
        # Remove code blocks
        cleaned = re.sub(self.code_pattern, '', text, flags=re.DOTALL)
        # Remove multiple spaces
        cleaned = ' '.join(cleaned.split())
        return cleaned.strip()

    def _detect_language(self, text: str) -> str:
        """Detect language (Python, JavaScript, etc)"""
        text_lower = text.lower()
        
        languages = {
            'python': ['python', 'def ', 'import '],
            'javascript': ['javascript', 'const ', 'function '],
            'java': ['java', 'class ', 'public '],
            'sql': ['sql', 'select ', 'from '],
            'html': ['html', '<div', '<body'],
            'css': ['css', 'selector', 'property'],
        }
        
        for lang, keywords in languages.items():
            for keyword in keywords:
                if keyword in text_lower:
                    return lang
        
        return 'unknown'

    def _detect_code_language(self, first_line: str, preceding_text: str) -> str:
        """Detect code language from markdown hint"""
        # Look for markdown hint (```python, ```js, etc)
        match = re.search(r'```(\w+)', preceding_text[-50:])
        if match:
            return match.group(1)
        
        return self._detect_language(first_line)

    def _classify_url(self, url: str) -> str:
        """Classify URL type"""
        url_lower = url.lower()
        
        if any(p in url_lower for p in ['youtube', 'vimeo', 'twitch']):
            return 'video'
        if any(e in url_lower for e in ['.pdf', '.doc', '.xlsx']):
            return 'document'
        if any(e in url_lower for e in ['.zip', '.rar', '.7z']):
            return 'archive'
        if any(p in url_lower for p in ['github', 'gitlab', 'bitbucket']):
            return 'code'
        if any(p in url_lower for p in ['stackoverflow', 'medium', 'dev.to']):
            return 'article'
        
        return 'link'

    def _generate_summary(self, messages: List[Dict]) -> str:
        """Generate summary of chat"""
        if not messages:
            return "Empty chat"
        
        total_msgs = len(messages)
        total_words = sum(m['length'] for m in messages)
        has_code = any(m['has_code'] for m in messages)
        
        summary = f"{total_msgs} messages, {total_words} total words"
        if has_code:
            summary += ", contains code"
        
        return summary

    def _deduplicate_links(self, links: List[Dict]) -> List[Dict]:
        """Remove duplicate links"""
        seen = set()
        unique = []
        for link in links:
            url = link['url']
            if url not in seen:
                seen.add(url)
                unique.append(link)
        return unique

    def _extract_topics(self, messages: List[Dict]) -> List[str]:
        """Extract topics from messages"""
        topics = set()
        
        # Simple heuristic: look for specific keywords/phrases
        topic_keywords = {
            'python': ['python', 'def ', 'import ', 'django', 'flask'],
            'web_development': ['html', 'css', 'javascript', 'react', 'vue'],
            'devops': ['docker', 'kubernetes', 'ci/cd', 'deployment'],
            'database': ['sql', 'mongodb', 'redis', 'database'],
            'security': ['security', 'encryption', 'jwt', 'oauth'],
        }
        
        # Search in cleaned text
        all_text = ' '.join(m['text'].lower() for m in messages)
        
        for topic, keywords in topic_keywords.items():
            if any(kw in all_text for kw in keywords):
                topics.add(topic)
        
        # Also search in code block languages (FIXED!)
        for m in messages:
            if 'code_blocks' in m:
                for code_block in m.get('code_blocks', []):
                    lang = code_block.get('language', '').lower()
                    if lang == 'python':
                        topics.add('python')
                    elif lang in ['javascript', 'js', 'jsx', 'tsx']:
                        topics.add('web_development')
                    elif lang in ['sql', 'mysql', 'postgresql']:
                        topics.add('database')
                    elif lang == 'html':
                        topics.add('web_development')
                    elif lang == 'css':
                        topics.add('web_development')
        
        # Also check raw text for language mentions
        for m in messages:
            if 'raw' in m:
                raw_lower = m['raw'].lower()
                for topic, keywords in topic_keywords.items():
                    if any(kw in raw_lower for kw in keywords):
                        topics.add(topic)
        
        return list(topics)
