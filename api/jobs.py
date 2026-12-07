"""Vercel Python function: GET /api/jobs (vercel.json rewrites /jobs here)."""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from jobfeed.api import JobsHandler


class handler(JobsHandler):  # Vercel looks for a class named `handler`
    pass
