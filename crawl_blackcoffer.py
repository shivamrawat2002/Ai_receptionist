import os
import requests
from bs4 import BeautifulSoup
import json
import time
from urllib.parse import urljoin, urlparse
from collections import deque


class BlackcofferResearcher:
    """Research tool to gather information about Blackcoffer from multiple sources"""
    
    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.9',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Referer': 'https://www.google.com/',
        }
        self.session = requests.Session()
        self.session.headers.update(self.headers)
        self.all_data = []
    
    def get_important_urls(self):
        """Get list of important URLs to scrape about Blackcoffer"""
        return [
            # Official website pages
            "https://www.blackcoffer.com",
            "https://www.blackcoffer.com/about-us",
            "https://www.blackcoffer.com/services",
            "https://www.blackcoffer.com/contact",
            "https://www.blackcoffer.com/blog",
            "https://www.blackcoffer.com/careers",
            "https://www.blackcoffer.com/team",
            "https://www.blackcoffer.com/case-studies",
            "https://www.blackcoffer.com/portfolio",
            "https://www.blackcoffer.com/clients",
            
            # Review and company info sites
            "https://www.ambitionbox.com/overview/blackcoffer-overview",
            "https://www.glassdoor.co.in/Overview/Working-at-Blackcoffer-EI_IE2890305.11,22.htm",
            "https://www.linkedin.com/company/blackcoffer",
            "https://www.crunchbase.com/organization/blackcoffer",
            "https://www.startupindia.gov.in/",
            
            # Social media and business profiles
            "https://twitter.com/blackcoffer",
            "https://www.facebook.com/blackcoffer",
            "https://www.instagram.com/blackcoffer/",
            "https://in.indeed.com/cmp/Blackcoffer",
            "https://www.linkedin.com/company/blackcoffer/posts/?feedView=all",

            
            # Tech and startup directories
            "https://yourstory.com/companies/blackcoffer",
            "https://www.tracxn.com/d/companies/blackcoffer",
            "https://www.ambitionbox.com/overview/blackcoffer-overview",
            # Additional review sites
            "https://www.google.com/search?q=blackcoffer+reviews",
            "https://clutch.co/profile/blackcoffer",
            "https://www.goodfirms.co/company/blackcoffer",
        ]
    
    def scrape_url(self, url, source_type="External Source"):
        """Scrape a single URL"""
        print(f"  🔍 {url}")
        
        try:
            time.sleep(2)  # Respectful delay
            response = self.session.get(url, timeout=15, allow_redirects=True)
            
            # Handle different status codes
            if response.status_code == 404:
                print(f"     ⚠️ 404 Not Found")
                return None
            elif response.status_code == 403:
                print(f"     ⚠️ 403 Forbidden - Access Denied")
                return None
            
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, "html.parser")
            
            # Extract content
            content = self._extract_content(soup)
            title = soup.title.string if soup.title else "No title"
            
            # Extract meta description
            meta_desc = soup.find("meta", attrs={"name": "description"})
            description = meta_desc.get("content", "") if meta_desc else ""
            
            data = {
                "url": url,
                "title": title.strip() if title else "No title",
                "description": description,
                "content": content,
                "source": source_type,
                "status": "success"
            }
            
            print(f"     ✅ {len(content)} chars extracted")
            return data
            
        except requests.exceptions.Timeout:
            print(f"     ⏱️ Timeout")
            return None
        except requests.exceptions.RequestException as e:
            print(f"     ❌ Error: {str(e)[:50]}")
            return None
        except Exception as e:
            print(f"     ❌ Unexpected error: {str(e)[:50]}")
            return None
    
    def crawl_website(self, base_url, max_pages=50):
        """Crawl the Blackcoffer website with improved link detection"""
        print(f"\n{'='*80}")
        print(f"🌐 CRAWLING WEBSITE: {base_url}")
        print(f"{'='*80}\n")
        
        # Start with common pages
        initial_urls = [
            base_url,
            f"{base_url}/about",
            f"{base_url}/about-us",
            f"{base_url}/services",
            f"{base_url}/solutions",
            f"{base_url}/products",
            f"{base_url}/contact",
            f"{base_url}/contact-us",
            f"{base_url}/blog",
            f"{base_url}/careers",
            f"{base_url}/team",
            f"{base_url}/portfolio",
            f"{base_url}/case-studies",
            f"{base_url}/clients",
            f"{base_url}/testimonials",
            f"{base_url}/technology",
            f"{base_url}/industries",
            f"{base_url}/resources",
        ]
        
        visited = set()
        to_visit = deque(initial_urls)
        crawled_data = []
        
        while to_visit and len(visited) < max_pages:
            url = to_visit.popleft()
            url = url.rstrip('/')
            
            if url in visited:
                continue
            
            visited.add(url)
            print(f"  [{len(visited)}/{max_pages}] Crawling...")
            
            data = self.scrape_url(url, "Website Crawl")
            
            if data:
                crawled_data.append(data)
                
                # Parse HTML to find more links
                try:
                    response = self.session.get(url, timeout=10)
                    soup = BeautifulSoup(response.text, "html.parser")
                    
                    # Find all links
                    links = soup.find_all("a", href=True)
                    new_links = 0
                    
                    for link in links:
                        href = link.get("href", "").strip()
                        
                        if not href or href.startswith("#") or href.startswith("javascript:") or href.startswith("mailto:"):
                            continue
                        
                        # Build full URL
                        if href.startswith("/"):
                            full_url = urljoin(base_url, href)
                        elif href.startswith("http"):
                            full_url = href
                        else:
                            full_url = urljoin(url, href)
                        
                        # Only same domain
                        if urlparse(full_url).netloc == urlparse(base_url).netloc:
                            clean_url = full_url.split('#')[0].split('?')[0].rstrip('/')
                            
                            # Skip files
                            if not any(clean_url.endswith(ext) for ext in ['.pdf', '.jpg', '.png', '.zip', '.doc']):
                                if clean_url not in visited and clean_url not in to_visit:
                                    to_visit.append(clean_url)
                                    new_links += 1
                    
                    if new_links > 0:
                        print(f"     ➕ {new_links} new links added to queue")
                        
                except:
                    pass
        
        print(f"\n✅ Website crawl complete: {len(crawled_data)} pages")
        return crawled_data
    
    def scrape_external_sources(self, urls):
        """Scrape external URLs about Blackcoffer"""
        print(f"\n{'='*80}")
        print(f"📄 SCRAPING EXTERNAL SOURCES")
        print(f"{'='*80}\n")
        
        scraped_data = []
        
        for i, url in enumerate(urls, 1):
            print(f"[{i}/{len(urls)}]")
            data = self.scrape_url(url, "External Source")
            
            if data:
                scraped_data.append(data)
        
        print(f"\n✅ External sources scraped: {len(scraped_data)} pages")
        return scraped_data
    
    def _extract_content(self, soup):
        """Extract meaningful content from page"""
        # Remove unwanted elements
        for element in soup(["script", "style", "nav", "footer", "header", "aside", "iframe", "noscript"]):
            element.decompose()
        
        content_parts = []
        
        # Try main content areas
        main_selectors = [
            'main', 'article', '[role="main"]',
            '.content', '#content', '.main-content',
            '.post-content', '.entry-content', '.page-content'
        ]
        
        for selector in main_selectors:
            elements = soup.select(selector)
            if elements:
                for elem in elements:
                    text = elem.get_text(separator='\n', strip=True)
                    if len(text) > 100:
                        content_parts.append(text)
        
        # Extract headings
        for heading in soup.find_all(['h1', 'h2', 'h3']):
            text = heading.get_text(strip=True)
            if text and len(text) > 5:
                content_parts.append(f"\n## {text}\n")
        
        # Extract paragraphs
        for p in soup.find_all('p'):
            text = p.get_text(strip=True)
            if len(text) > 30:
                content_parts.append(text)
        
        # Extract lists
        for li in soup.find_all('li'):
            text = li.get_text(strip=True)
            if len(text) > 10:
                content_parts.append(f"• {text}")
        
        # Fallback
        if not content_parts:
            content_parts = [soup.get_text(separator='\n', strip=True)]
        
        content = '\n\n'.join(content_parts)
        lines = [line.strip() for line in content.split('\n') if line.strip()]
        return '\n'.join(lines)
    
    def save_results(self):
        """Save all collected data"""
        os.makedirs("data", exist_ok=True)
        
        # Save as JSON
        json_file = "data/blackcoffer_complete_research.json"
        with open(json_file, "w", encoding="utf-8") as f:
            json.dump(self.all_data, f, indent=2, ensure_ascii=False)
        
        # Save as readable text
        txt_file = "data/blackcoffer_complete_research.txt"
        with open(txt_file, "w", encoding="utf-8") as f:
            for item in self.all_data:
                f.write(f"\n{'='*80}\n")
                f.write(f"SOURCE: {item.get('source', 'Unknown')}\n")
                f.write(f"URL: {item.get('url', 'No URL')}\n")
                f.write(f"TITLE: {item.get('title', 'No title')}\n")
                if item.get('description'):
                    f.write(f"DESCRIPTION: {item['description']}\n")
                f.write(f"{'='*80}\n\n")
                f.write(item.get('content', 'No content'))
                f.write(f"\n\n")
        
        # Save summary
        summary_file = "data/research_summary.txt"
        with open(summary_file, "w", encoding="utf-8") as f:
            f.write("BLACKCOFFER RESEARCH SUMMARY\n")
            f.write("="*80 + "\n\n")
            f.write(f"Total sources collected: {len(self.all_data)}\n\n")
            
            sources = {}
            for item in self.all_data:
                source = item.get('source', 'Unknown')
                sources[source] = sources.get(source, 0) + 1
            
            f.write("Breakdown by source:\n")
            for source, count in sources.items():
                f.write(f"  • {source}: {count}\n")
            
            f.write("\n" + "="*80 + "\n\n")
            f.write("Successfully scraped URLs:\n")
            for i, item in enumerate(self.all_data, 1):
                f.write(f"{i}. [{item.get('source')}] {item.get('url', 'No URL')}\n")
        
        print(f"\n💾 Data saved to:")
        print(f"   • {json_file}")
        print(f"   • {txt_file}")
        print(f"   • {summary_file}")
    
    def research_blackcoffer(self):
        """Complete research workflow"""
        print("="*80)
        print("BLACKCOFFER COMPLETE RESEARCH")
        print("="*80)
        
        # Step 1: Crawl official website
        website_data = self.crawl_website("https://www.blackcoffer.com", max_pages=100)
        self.all_data.extend(website_data)
        
        # Step 2: Get important external URLs
        important_urls = self.get_important_urls()
        
        # Step 3: Scrape external sources
        external_data = self.scrape_external_sources(important_urls)
        self.all_data.extend(external_data)
        
        # Step 4: Save everything
        self.save_results()
        
        # Print summary
        print("\n" + "="*80)
        print("✅ RESEARCH COMPLETE!")
        print("="*80)
        print(f"📊 Total sources collected: {len(self.all_data)}")
        
        sources = {}
        for item in self.all_data:
            source = item.get('source', 'Unknown')
            sources[source] = sources.get(source, 0) + 1
        
        print("\n📈 Breakdown:")
        for source, count in sources.items():
            print(f"   • {source}: {count}")
        print("="*80)


def main():
    researcher = BlackcofferResearcher()
    researcher.research_blackcoffer()


if __name__ == "__main__":
    main()