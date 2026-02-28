# src/profiles/__init__.py
from .c_hash import CSharpProfile
from .python import PythonProfile
from .react import ReactProfile
from .rust import RustProfile

def get_profile_map():
    """
    Returns a dictionary of available profiles.
    Key: Display Name (e.g., "Python")
    Value: Profile Instance
    """
    profiles = [
        CSharpProfile(),
        PythonProfile(),
        ReactProfile(),
        RustProfile()
    ]
    return {p.name: p for p in profiles}