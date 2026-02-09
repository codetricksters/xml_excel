"""
Windows Build Script for XML to Excel Converter

This script builds a portable Windows executable using PyInstaller.

Usage:
    python build_exe.py          # Build executable
    python build_exe.py --clean  # Clean and rebuild
    python build_exe.py --zip    # Build and create ZIP archive
"""

import sys
import os
import shutil
import subprocess
import zipfile
from pathlib import Path
import argparse


class XMLExcelBuilder:
    """Builder for creating Windows executables."""
    
    def __init__(self, project_root: Path = None):
        """
        Initialize the builder.
        
        Args:
            project_root: Root directory of the project
        """
        self.project_root = project_root or Path(__file__).parent
        self.spec_file = self.project_root / 'xml_excel.spec'
        self.dist_dir = self.project_root / 'dist' / 'XMLToExcelConverter'
        self.build_dir = self.project_root / 'build'
        self.output_dir = self.project_root / 'windows_release'
        
        if not self.spec_file.exists():
            raise FileNotFoundError(f"PyInstaller spec file not found: {self.spec_file}")
    
    def clean(self) -> None:
        """Remove build artifacts."""
        print("🧹 Cleaning build artifacts...")
        
        dirs_to_remove = [self.build_dir, self.project_root / 'dist']
        for dir_path in dirs_to_remove:
            if dir_path.exists():
                shutil.rmtree(dir_path)
                print(f"   Removed {dir_path.name}")
        
        # Remove spec cache
        for spec_cache in [f for f in self.project_root.glob('*.spec') if f.name != self.spec_file.name]:
            spec_cache.unlink()
    
    def check_dependencies(self) -> None:
        """Check if required tools are installed."""
        print("✓ Checking dependencies...")
        
        required_packages = ['pyinstaller', 'flask', 'pandas', 'openpyxl', 'xmltodict']
        
        for package in required_packages:
            try:
                __import__(package.replace('-', '_'))
                print(f"   ✓ {package}")
            except ImportError:
                print(f"   ✗ {package} - NOT FOUND")
                print(f"\n❌ Please install missing packages:")
                print(f"   pip install {package}")
                sys.exit(1)
    
    def build(self) -> bool:
        """
        Build the executable using PyInstaller.
        
        Returns:
            True if successful, False otherwise
        """
        print("\n🔨 Building executable...")
        print(f"   Spec file: {self.spec_file}")
        print(f"   Output dir: {self.dist_dir}")
        
        try:
            # Run PyInstaller
            result = subprocess.run(
                [
                    sys.executable,
                    '-m', 'pyinstaller',
                    str(self.spec_file),
                    '--clean',
                    '--noconfirm',
                ],
                cwd=str(self.project_root),
                capture_output=True,
                text=True,
            )
            
            if result.returncode != 0:
                print(f"\n❌ PyInstaller failed:")
                print(result.stdout)
                print(result.stderr)
                return False
            
            print(result.stdout)
            print("\n✓ Build successful!")
            return True
            
        except Exception as e:
            print(f"\n❌ Build failed: {e}")
            return False
    
    def verify_build(self) -> bool:
        """
        Verify that the executable was built successfully.
        
        Returns:
            True if executable exists and is valid
        """
        exe_path = self.dist_dir / 'XMLToExcelConverter.exe'
        
        if not exe_path.exists():
            print(f"\n❌ Executable not found: {exe_path}")
            return False
        
        # Check file size (should be > 50MB typically)
        size_mb = exe_path.stat().st_size / (1024 * 1024)
        
        if size_mb < 50:
            print(f"⚠️  Warning: Executable seems small ({size_mb:.1f}MB)")
        
        print(f"✓ Executable verified ({size_mb:.1f}MB)")
        return True
    
    def create_zip_archive(self) -> None:
        """Create a portable ZIP archive."""
        print("\n📦 Creating ZIP archive...")
        
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        zip_path = self.output_dir / 'XMLToExcelConverter.zip'
        
        # Remove old archive
        if zip_path.exists():
            zip_path.unlink()
        
        # Create archive
        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zf:
            # Add executable and dependencies
            for root, dirs, files in os.walk(self.dist_dir):
                for file in files:
                    file_path = Path(root) / file
                    arcname = file_path.relative_to(self.dist_dir.parent)
                    zf.write(file_path, arcname=arcname)
                    
            # Add README
            readme_path = self.project_root / 'README_WINDOWS.md'
            if readme_path.exists():
                zf.write(readme_path, arcname='README.md')
        
        print(f"✓ ZIP archive created: {zip_path}")
        print(f"  Size: {zip_path.stat().st_size / (1024 * 1024):.1f}MB")
    
    def create_summary(self) -> None:
        """Create a build summary."""
        print("\n" + "=" * 70)
        print("BUILD COMPLETE")
        print("=" * 70)
        
        exe_path = self.dist_dir / 'XMLToExcelConverter.exe'
        
        if exe_path.exists():
            print(f"\n✓ Executable: {exe_path}")
            print(f"  Size: {exe_path.stat().st_size / (1024 * 1024):.1f}MB")
            print(f"\n📌 Distribution location:")
            print(f"   {self.dist_dir}")
            print(f"\n🚀 To run:")
            print(f"   1. Copy the entire 'XMLToExcelConverter' folder")
            print(f"   2. Run XMLToExcelConverter.exe")
            print(f"   3. Browser opens automatically")
            print(f"\n💾 No installation required!")
            print(f"   - Works on USB drives")
            print(f"   - No admin rights needed")
            print(f"   - No registry modifications")
        else:
            print("\n❌ Build failed - executable not found")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description='Build Windows executable for XML to Excel Converter'
    )
    parser.add_argument('--clean', action='store_true', help='Clean build artifacts first')
    parser.add_argument('--zip', action='store_true', help='Create ZIP archive after build')
    parser.add_argument('--skip-check', action='store_true', help='Skip dependency checks')
    
    args = parser.parse_args()
    
    try:
        builder = XMLExcelBuilder()
        
        if args.clean:
            builder.clean()
        
        if not args.skip_check:
            builder.check_dependencies()
        
        if builder.build():
            if builder.verify_build():
                if args.zip:
                    builder.create_zip_archive()
                builder.create_summary()
            else:
                sys.exit(1)
        else:
            sys.exit(1)
            
    except Exception as e:
        print(f"\n❌ Error: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
