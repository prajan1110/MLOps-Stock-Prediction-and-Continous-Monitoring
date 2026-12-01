"""
RUN - Single Entry Point
Starts both backend and frontend with one command

Usage: python run.py
"""

import subprocess
import sys
import logging

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ============================================================================
# START FRONTEND
# ============================================================================

def start_frontend():
    """Start frontend (Streamlit dashboard)"""
    try:
        logger.info("\n🖥️  Starting dashboard...")
        logger.info("   URL: http://localhost:8501")
        logger.info("\n💡 Press Ctrl+C to stop\n")
        
        # Streamlit initializes its backend workers once from frontend.py.
        subprocess.run([
            sys.executable, "-m", "streamlit", "run", "frontend.py",
            "--server.headless=true"
        ])
    except KeyboardInterrupt:
        logger.info("\n🛑 Shutting down...")
    except Exception as e:
        logger.error(f"❌ Frontend error: {e}")

# ============================================================================
# MAIN
# ============================================================================

def main():
    """Main entry point"""
    print("=" * 80)
    print("📈 STOCK PREDICTION SYSTEM")
    print("=" * 80)
    print("\nStarting:")
    print("   ✓ Dashboard and its backend workers\n")

    start_frontend()

if __name__ == "__main__":
    main()
