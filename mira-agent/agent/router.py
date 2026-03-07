"""
Request Router - Decides Chat vs Action
"""

def route_request(user_input: str) -> str:
    """Decide: simple chat (Gemini) or action (Groq)?"""
    
    # Keywords that indicate action needed
    action_keywords = [
        'buat', 'create', 'jalankan', 'run', 'install', 'buka', 'open',
        'search', 'cari', 'commit', 'git', 'file', 'folder', 'code',
        'notebook', 'list', 'hapus', 'delete', 'pindah', 'move',
        'lihat', 'look', 'see', 'baca', 'read', 'screenshot', 'layar', 'screen'  # Vision keywords
    ]
    
    input_lower = user_input.lower()
    
    # Check if action is needed
    if any(keyword in input_lower for keyword in action_keywords):
        return "ACTION"  # Use Groq
    else:
        return "CHAT"    # Use Gemini
