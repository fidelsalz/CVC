## @dataclass
### ALWAYS use @dataclass for:
- Data transfer objects (DTOs)
- Configuration classes  
- Entity/model classes
- Schema/response classes
- Any class where data storage is primary purpose

### Only avoid @dataclass when:
- Class is primarily behavioral (many methods)
- Complex inheritance requirements
- Performance-critical sections
- External framework constraints

## Type hinting
- ALL attributes must have type hints
- Use specific types (str, int, datetime, etc.)
- Use Optional[] for nullable fields
- Use proper imports from typing module
- Avoid using 'Any' type unless absolutely necessary
