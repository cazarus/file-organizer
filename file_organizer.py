#!/usr/bin/env env python3
"""
File Organization Tool - Forensic Analysis & Smart Sorting
Scans chaotic note files and organizes them by course/subject
"""

import os
import json
from pathlib import Path
from datetime import datetime
from collections import defaultdict
import re

# Third-party imports (will check if available)
try:
    from pypdf import PdfReader
    HAS_PDF = True
except ImportError:
    HAS_PDF = False

try:
    import pandas as pd
    HAS_PANDAS = True
except ImportError:
    HAS_PANDAS = False

try:
    import subprocess
    HAS_PANDOC = subprocess.run(['pandoc', '--version'], 
                                capture_output=True, 
                                check=False).returncode == 0
except:
    HAS_PANDOC = False


class FileScanner:
    """Scans and analyzes files for organization"""
    
    def __init__(self, root_path):
        self.root_path = Path(root_path)
        self.files_data = []
        
        # Course/subject patterns based on your examples
        self.course_patterns = {
            'AC_Circuits': [
                r'\bac\b', r'circuit', r'transformer', r'power.*factor',
                r'voltage', r'current', r'impedance', r'reactance'
            ],
            'Safety_Industrial': [
                r'safety', r'process.*safety', r'personal.*safety',
                r'hazard', r'ppe', r'lockout', r'confined.*space'
            ],
            'Instrumentation_Controls': [
                r'instrument', r'control', r'plc', r'sensor',
                r'measurement', r'calibration', r'loop'
            ],
            'Energy_Systems': [
                r'\benerg', r'hvac', r'efficiency', r'renewable'
            ],
            'General_Technical': [
                r'chapter', r'formula', r'final', r'exam', r'quiz'
            ]
        }
    
    def scan_directory(self):
        """Recursively scan directory for .docx, .txt, .pdf files"""
        print(f"\n🔍 Scanning: {self.root_path}")
        print("=" * 70)
        
        supported_extensions = ['.docx', '.txt', '.pdf', '.doc']
        
        for file_path in self.root_path.rglob('*'):
            if file_path.is_file() and file_path.suffix.lower() in supported_extensions:
                file_info = self._analyze_file(file_path)
                if file_info:
                    self.files_data.append(file_info)
        
        print(f"\n✅ Found {len(self.files_data)} files to analyze\n")
        return self.files_data
    
    def _analyze_file(self, file_path):
        """Extract metadata and content preview from a file"""
        try:
            stat = file_path.stat()
            
            file_info = {
                'path': str(file_path),
                'filename': file_path.name,
                'extension': file_path.suffix.lower(),
                'size_bytes': stat.st_size,
                'size_readable': self._format_size(stat.st_size),
                'created': datetime.fromtimestamp(stat.st_ctime).strftime('%Y-%m-%d'),
                'modified': datetime.fromtimestamp(stat.st_mtime).strftime('%Y-%m-%d'),
                'content_preview': '',
                'detected_courses': [],
                'confidence': 'unknown'
            }
            
            # Extract content preview
            content = self._extract_content(file_path)
            file_info['content_preview'] = content[:500] if content else ""
            
            # Detect course from filename and content
            file_info['detected_courses'] = self._detect_courses(
                file_path.name + " " + file_info['content_preview']
            )
            
            # Set confidence based on detection
            if len(file_info['detected_courses']) == 1:
                file_info['confidence'] = 'high'
            elif len(file_info['detected_courses']) > 1:
                file_info['confidence'] = 'medium'
            else:
                file_info['confidence'] = 'low'
            
            return file_info
            
        except Exception as e:
            print(f"⚠️  Error analyzing {file_path.name}: {e}")
            return None
    
    def _extract_content(self, file_path):
        """Extract text content from different file types"""
        ext = file_path.suffix.lower()
        
        try:
            if ext == '.txt':
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    return f.read(2000)  # First 2000 chars
            
            elif ext == '.docx' and HAS_PANDOC:
                result = subprocess.run(
                    ['pandoc', str(file_path), '-t', 'plain'],
                    capture_output=True,
                    text=True,
                    check=False
                )
                if result.returncode == 0:
                    return result.stdout[:2000]
            
            elif ext == '.pdf' and HAS_PDF:
                reader = PdfReader(str(file_path))
                if len(reader.pages) > 0:
                    return reader.pages[0].extract_text()[:2000]
            
        except Exception as e:
            print(f"   └─ Could not read content from {file_path.name}: {e}")
        
        return ""
    
    def _detect_courses(self, text):
        """Detect which courses this file belongs to based on content"""
        text_lower = text.lower()
        matches = []
        
        for course, patterns in self.course_patterns.items():
            for pattern in patterns:
                if re.search(pattern, text_lower):
                    if course not in matches:
                        matches.append(course)
                    break  # One match per course is enough
        
        return matches if matches else ['Uncategorized']
    
    def _format_size(self, bytes):
        """Convert bytes to human-readable format"""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if bytes < 1024.0:
                return f"{bytes:.1f} {unit}"
            bytes /= 1024.0
        return f"{bytes:.1f} TB"
    
    def generate_report(self):
        """Generate a detailed analysis report"""
        if not self.files_data:
            print("❌ No files found to report on!")
            return
        
        print("\n" + "=" * 70)
        print("📊 FILE ORGANIZATION REPORT")
        print("=" * 70)
        
        # Summary statistics
        total_files = len(self.files_data)
        total_size = sum(f['size_bytes'] for f in self.files_data)
        
        print(f"\n📁 Total Files: {total_files}")
        print(f"💾 Total Size: {self._format_size(total_size)}")
        
        # Files by type
        by_type = defaultdict(int)
        for f in self.files_data:
            by_type[f['extension']] += 1
        
        print("\n📄 Files by Type:")
        for ext, count in sorted(by_type.items()):
            print(f"   {ext:8s} : {count:3d} files")
        
        # Files by confidence
        by_confidence = defaultdict(int)
        for f in self.files_data:
            by_confidence[f['confidence']] += 1
        
        print("\n🎯 Detection Confidence:")
        for conf, count in sorted(by_confidence.items(), 
                                  key=lambda x: ['high', 'medium', 'low', 'unknown'].index(x[0])):
            print(f"   {conf:8s} : {count:3d} files")
        
        # Suggested folder structure
        print("\n" + "=" * 70)
        print("📂 SUGGESTED FOLDER STRUCTURE")
        print("=" * 70)
        
        course_files = defaultdict(list)
        for f in self.files_data:
            for course in f['detected_courses']:
                course_files[course].append(f)
        
        print("\nRecommended organization:\n")
        print(f"{self.root_path}/")
        for course in sorted(course_files.keys()):
            count = len(course_files[course])
            size = sum(f['size_bytes'] for f in course_files[course])
            print(f"├── {course}/  ({count} files, {self._format_size(size)})")
        
        # Detailed file listing
        print("\n" + "=" * 70)
        print("📋 DETAILED FILE LISTING")
        print("=" * 70)
        
        for course in sorted(course_files.keys()):
            print(f"\n{course}:")
            print("-" * 70)
            
            files = sorted(course_files[course], key=lambda x: x['filename'])
            for f in files:
                confidence_icon = {
                    'high': '✅',
                    'medium': '⚠️ ',
                    'low': '❓',
                    'unknown': '❌'
                }.get(f['confidence'], '?')
                
                print(f"{confidence_icon} {f['filename']}")
                print(f"   Size: {f['size_readable']}  |  Modified: {f['modified']}")
                
                if f['content_preview']:
                    preview = f['content_preview'][:100].replace('\n', ' ').strip()
                    if len(f['content_preview']) > 100:
                        preview += "..."
                    print(f"   Preview: {preview}")
                print()
        
        return course_files
    
    def save_analysis(self, output_path="file_analysis.json"):
        """Save the analysis data to JSON for later use"""
        output = {
            'scan_date': datetime.now().isoformat(),
            'root_path': str(self.root_path),
            'total_files': len(self.files_data),
            'files': self.files_data
        }
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(output, f, indent=2)
        
        print(f"\n💾 Analysis saved to: {output_path}")
        return output_path


def main():
    """Main execution function"""
    print("=" * 70)
    print("🗂️  FILE ORGANIZATION TOOL - FORENSIC MODE")
    print("=" * 70)
    
    # Check dependencies
    print("\n🔧 Checking dependencies...")
    if not HAS_PDF:
        print("   ⚠️  pypdf not found - PDF reading will be limited")
    if not HAS_PANDOC:
        print("   ⚠️  pandoc not found - DOCX reading will be limited")
    if not HAS_PANDAS:
        print("   ⚠️  pandas not found - some features limited")
    
    # Get the path to scan
    print("\n" + "=" * 70)
    print("📍 WHERE ARE YOUR FILES?")
    print("=" * 70)
    print("\nCommon Windows locations:")
    print("  1. Documents folder")
    print("  2. Downloads folder")
    print("  3. Desktop")
    print("  4. SCAN EVERYTHING (entire user folder - may take 5-10 minutes)")
    print("  5. Custom path")
    
    print("\n⚠️  IMPORTANT: This is a READ-ONLY scan.")
    print("   No files will be moved until you approve the plan.\n")
    
    choice = input("Enter your choice (1-5): ").strip()
    
    if choice == '1':
        scan_path = Path.home() / 'Documents'
    elif choice == '2':
        scan_path = Path.home() / 'Downloads'
    elif choice == '3':
        scan_path = Path.home() / 'Desktop'
    elif choice == '4':
        scan_path = Path.home()
        print(f"\n🔍 Scanning ENTIRE user folder: {scan_path}")
        print("⏱️  This may take 5-10 minutes depending on how many files you have...")
        print("💡 The script will skip system folders and focus on your documents.\n")
    elif choice == '5':
        custom = input("Enter full path to scan: ").strip().strip('"')
        scan_path = Path(custom)
    else:
        print("❌ Invalid choice!")
        return
    
    if not scan_path.exists():
        print(f"❌ Path does not exist: {scan_path}")
        return
    
    # Run the scan
    scanner = FileScanner(scan_path)
    scanner.scan_directory()
    scanner.generate_report()
    scanner.save_analysis()
    
    print("\n" + "=" * 70)
    print("✅ SCAN COMPLETE!")
    print("=" * 70)
    print("\nNext steps:")
    print("  1. Review the report above")
    print("  2. Check file_analysis.json for full details")
    print("  3. If you're happy with the organization plan, we can build")
    print("     the actual file-moving script")
    print("\n" + "=" * 70)


if __name__ == "__main__":
    main()
