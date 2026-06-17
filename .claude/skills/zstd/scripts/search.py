#!/usr/bin/env python3
import sys
import ssl
import urllib.request
import urllib.parse
import json
from html.parser import HTMLParser

class SearxngHTMLParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.results = []
        self.current_result = None
        self.in_title_link = False
        self.in_content = False
        self.title_text = []
        self.content_text = []
        self.in_h3 = False

    def handle_starttag(self, tag, attrs):
        attrs_dict = dict(attrs)
        if tag == 'article' and 'result' in attrs_dict.get('class', ''):
            self.current_result = {'title': '', 'url': '', 'content': ''}
        elif self.current_result is not None:
            if tag == 'h3':
                self.in_h3 = True
            elif tag == 'a' and self.in_h3:
                self.current_result['url'] = attrs_dict.get('href', '')
                self.in_title_link = True
                self.title_text = []
            elif tag == 'p' and attrs_dict.get('class') == 'content':
                self.in_content = True
                self.content_text = []

    def handle_endtag(self, tag):
        if tag == 'article':
            if self.current_result:
                self.current_result['title'] = "".join(self.title_text).strip()
                self.current_result['content'] = "".join(self.content_text).strip()
                if self.current_result['url']:
                    self.results.append(self.current_result)
                self.current_result = None
        elif tag == 'h3':
            self.in_h3 = False
        elif tag == 'a' and self.in_title_link:
            self.in_title_link = False
        elif tag == 'p' and self.in_content:
            self.in_content = False

    def handle_data(self, data):
        if self.in_title_link:
            self.title_text.append(data)
        elif self.in_content:
            self.content_text.append(data)

def search(query, limit=10, searxng_url="http://localhost:8085", verify_ssl=True):
    url = f"{searxng_url}/search?q={urllib.parse.quote(query)}"
    ctx = ssl.create_default_context() if verify_ssl else ssl._create_unverified_context()
    req = urllib.request.Request(
        url, 
        headers={'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'}
    )
    try:
        with urllib.request.urlopen(req, timeout=10, context=ctx) as response:
            html = response.read().decode('utf-8')
            parser = SearxngHTMLParser()
            parser.feed(html)
            return parser.results[:limit]
    except Exception as e:
        # Return error info in a structured way so the caller knows what happened
        return [{"error": f"SearXNG search failed: {str(e)}"}]

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(json.dumps([{"error": "No query provided. Usage: python3 search.py <query>"}], ensure_ascii=False))
        sys.exit(1)
        
    query_str = sys.argv[1]
    limit_num = 10
    if len(sys.argv) >= 3:
        try:
            limit_num = int(sys.argv[2])
        except ValueError:
            pass
            
    if len(sys.argv) >= 4:
        searxng_base = sys.argv[3]
    elif len(sys.argv) == 3 and sys.argv[2].startswith("http"):
        searxng_base = sys.argv[2]
        limit_num = 10
    else:
        searxng_base = "http://localhost:8085"

    verify = not searxng_base.startswith("https")
    search_results = search(query_str, limit_num, searxng_base, verify)
    print(json.dumps(search_results, indent=2, ensure_ascii=False))
