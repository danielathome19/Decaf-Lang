"""Enhanced symbol table for the Decaf compiler with code generation support."""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from interpreter.ast_nodes import Type, FunctionDecl


@dataclass
class VarInfo:
    """Information about a variable for code generation."""
    name: str
    type: Type
    scope: str                      # 'global', 'local', 'parameter', 'field'
    offset: int = 0                 # Stack offset for locals/params, field offset for fields
    register: Optional[str] = None  # Register assignment if any


@dataclass
class FunctionInfo:
    """Information about a function for code generation."""
    name: str
    label: str  # MIPS label (_functionName or _ClassName_methodName)
    return_type: Type
    parameters: List[VarInfo]
    local_vars: List[VarInfo] = None
    stack_frame_size: int = 0
    
    def __post_init__(self):
        if self.local_vars is None:
            self.local_vars = []


@dataclass
class ClassInfo:
    """Information about a class for code generation."""
    name: str
    extends: Optional[str]
    implements: List[str]
    fields: Dict[str, VarInfo]            # field_name -> VarInfo with offset
    methods: Dict[str, FunctionInfo]      # method_name -> FunctionInfo
    vtable_label: str                     # _ClassName_vtable
    vtable: List[str] = None              # List of method labels in vtable order
    field_offsets: Dict[str, int] = None  # field_name -> byte offset
    object_size: int = 0                  # Total size in bytes (including vtable pointer)
    
    def __post_init__(self):
        if self.vtable is None:
            self.vtable = []
        if self.field_offsets is None:
            self.field_offsets = {}


@dataclass
class InterfaceInfo:
    """Information about an interface."""
    name: str
    methods: Dict[str, FunctionDecl]


class SymbolTable:
    """Basic symbol table with parent chaining."""
    
    def __init__(self, parent: Optional['SymbolTable'] = None, name: str = ""):
        self.parent = parent
        self.name = name
        self.symbols: Dict[str, Any] = {}
    
    def define(self, name: str, value: Any):
        """Define a symbol in this scope."""
        self.symbols[name] = value
    
    def lookup(self, name: str) -> Optional[Any]:
        """Look up a symbol, checking parent scopes."""
        if name in self.symbols:
            return self.symbols[name]
        if self.parent:
            return self.parent.lookup(name)
        return None
    
    def lookup_local(self, name: str) -> Optional[Any]:
        """Look up a symbol only in this scope."""
        return self.symbols.get(name)


class CompilerSymbolTable:
    """Enhanced symbol table for the compiler with code generation info."""
    
    def __init__(self):
        self.globals: Dict[str, VarInfo] = {}
        self.functions: Dict[str, FunctionInfo] = {}
        self.classes: Dict[str, ClassInfo] = {}
        self.interfaces: Dict[str, InterfaceInfo] = {}
        self.strings: Dict[str, str] = {}  # string_literal -> label (_string0, etc.)
        self.string_counter = 0
        
        # Current context
        self.current_function: Optional[FunctionInfo] = None
        self.current_class: Optional[ClassInfo] = None
        self.local_scopes: List[SymbolTable] = []
    
    def enter_function(self, func_info: FunctionInfo):
        """Enter a function scope."""
        self.current_function = func_info
        self.local_scopes = [SymbolTable(name=func_info.name)]
    
    def exit_function(self):
        """Exit a function scope."""
        self.current_function = None
        self.local_scopes = []
    
    def enter_scope(self):
        """Enter a nested scope."""
        parent = self.local_scopes[-1] if self.local_scopes else None
        self.local_scopes.append(SymbolTable(parent=parent, name=f"block_{len(self.local_scopes)}"))
    
    def exit_scope(self):
        """Exit a nested scope."""
        if self.local_scopes:
            self.local_scopes.pop()
    
    def current_scope(self) -> Optional[SymbolTable]:
        """Get the current scope."""
        return self.local_scopes[-1] if self.local_scopes else None
    
    def lookup_var(self, name: str) -> Optional[VarInfo]:
        """Look up a variable in current context."""
        # Check function local variables
        if self.current_function:
            # Check local variables
            for local_var in self.current_function.local_vars:
                if local_var.name == name:
                    return local_var
            
            # Check parameters
            for param in self.current_function.parameters:
                if param.name == name:
                    return param
        
        # Check locals in scopes (for nested blocks)
        if self.local_scopes:
            result = self.local_scopes[-1].lookup(name)
            if result:
                return result
        
        # Check class fields
        if self.current_class:
            if name in self.current_class.fields:
                return self.current_class.fields[name]
        
        # Check globals
        if name in self.globals:
            return self.globals[name]
        
        return None
    
    def add_string_literal(self, string_value: str) -> str:
        """Add a string literal and return its label."""
        if string_value in self.strings:
            return self.strings[string_value]
        
        label = f"_string{self.string_counter}"
        self.string_counter += 1
        self.strings[string_value] = label
        return label
    
    def get_function_label(self, class_name: Optional[str], func_name: str) -> str:
        """Get the MIPS label for a function or method."""
        if class_name:
            return f"_{class_name}_{func_name}"
        if func_name == "main":
            return "main"  # SPIM expects "main" without underscore
        return f"_{func_name}"
    
    def get_vtable_label(self, class_name: str) -> str:
        """Get the MIPS label for a class's vtable."""
        return f"_{class_name}_vtable"
    
    def compute_class_layout(self, class_name: str):
        """Compute field offsets and vtable for a class."""
        class_info = self.classes.get(class_name)
        if not class_info:
            return
        
        # Start with vtable pointer (4 bytes)
        offset = 4
        
        # Add parent fields first (if any)
        if class_info.extends:
            parent_info = self.classes.get(class_info.extends)
            if parent_info:
                # Copy parent's field offsets
                for field_name, field_offset in parent_info.field_offsets.items():
                    class_info.field_offsets[field_name] = field_offset
                offset = parent_info.object_size
        
        # Add this class's fields
        for field_name, field_info in class_info.fields.items():
            if field_name not in class_info.field_offsets:
                class_info.field_offsets[field_name] = offset
                field_info.offset = offset
                offset += 4  # All fields are 4 bytes (int, bool, pointers)
        
        class_info.object_size = offset
        
        # Build vtable
        if class_info.extends:
            parent_info = self.classes.get(class_info.extends)
            if parent_info:
                # Start with parent's vtable
                class_info.vtable = parent_info.vtable.copy()
        
        # Add/override methods
        for method_name, method_info in class_info.methods.items():
            # Check if method overrides parent method
            override_idx = -1
            if class_info.extends:
                parent_info = self.classes.get(class_info.extends)
                if parent_info and method_name in parent_info.methods:
                    # Find index in parent's vtable
                    parent_label = parent_info.methods[method_name].label
                    try:
                        override_idx = class_info.vtable.index(parent_label)
                    except ValueError:
                        pass
            
            if override_idx >= 0:
                # Override parent method
                class_info.vtable[override_idx] = method_info.label
            else:
                # Add new method
                class_info.vtable.append(method_info.label)
