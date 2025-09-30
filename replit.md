# Kashica Job Card Management System

## Overview

The Kashica Job Card Management System is a Streamlit-based web application designed to manage job cards for a printing or manufacturing business. The application allows users to create, view, edit, and search job cards, which contain detailed information about customer orders including specifications, materials, processing requirements, and job details. The system generates PDF documents for each job card and maintains a SQLite database for persistent storage.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Frontend Architecture

**Framework**: Streamlit web framework
- **Rationale**: Streamlit provides rapid development for data-centric applications with minimal frontend code, making it ideal for internal business tools
- **Page Structure**: Multi-page navigation using sidebar radio buttons (Create, View, Edit, Search, Dashboard)
- **Layout**: Wide layout with two-column forms for better space utilization
- **Pros**: Fast development, Python-only codebase, automatic reactive updates
- **Cons**: Limited customization compared to traditional web frameworks, less control over UI behavior

**State Management**: Streamlit's native session state
- **Rationale**: Built-in session state management eliminates need for external state management libraries
- **Approach**: Form data persistence across page interactions

### Backend Architecture

**Data Models**: Dataclass-based models
- **JobCard**: Main entity representing a complete work order with customer info, specifications, and processing requirements
- **JobDetail**: Line items for individual job components with description, quantity, rate, and payment
- **Rationale**: Dataclasses provide clean, type-safe data structures with minimal boilerplate
- **Pros**: Type hints improve code reliability, asdict() enables easy serialization
- **Cons**: Limited validation capabilities compared to libraries like Pydantic

**Business Logic Separation**: 
- `models.py`: Data structure definitions
- `database.py`: Data persistence layer
- `pdf_generator.py`: Document generation
- `utils.py`: Shared validation and formatting utilities
- **Rationale**: Separation of concerns improves maintainability and testability

### Data Storage

**Database**: SQLite
- **Rationale**: Lightweight, serverless database suitable for single-user or small team applications without deployment complexity
- **Schema**: Single `job_cards` table with auto-incrementing work order numbers
- **Data Serialization**: Job details stored as JSON text within the database
- **Pros**: Zero configuration, file-based storage, sufficient for application scale
- **Cons**: Limited concurrent write operations, not suitable for high-traffic multi-user scenarios

**Connection Management**: Function-based connection creation
- **Approach**: `get_connection()` creates new connections per operation
- **Rationale**: Simplifies connection lifecycle management in Streamlit's execution model
- **Alternative Considered**: Connection pooling (unnecessary for current scale)

### Document Generation

**PDF Library**: ReportLab
- **Rationale**: Comprehensive Python library for programmatic PDF generation with precise layout control
- **Approach**: Uses Platypus high-level API with tables, paragraphs, and custom styling
- **Page Format**: A4 size with 0.5-inch margins
- **Pros**: Full control over document layout, no external dependencies
- **Cons**: Steeper learning curve than template-based solutions

**Output Format**: In-memory bytes buffer
- **Rationale**: Enables both browser download and potential future email/storage integrations
- **Approach**: BytesIO buffer passed to SimpleDocTemplate

### Validation and Utilities

**Input Validation**: Regex-based validation utilities
- **Phone Numbers**: Indian 10-digit format validation
- **Email**: Standard email pattern validation
- **Work Order Numbers**: Integer validation with positive number constraint
- **Rationale**: Client-side validation improves user experience and data quality

**Formatting**: Consistent data presentation
- **Currency**: Indian Rupee format with thousand separators
- **Dates**: DD/MM/YYYY format for localization
- **Rationale**: Standardized formatting ensures consistent user experience

## External Dependencies

### Python Libraries

**Streamlit**: Web application framework
- **Purpose**: Primary UI framework for the application
- **Version Management**: Specified in requirements.txt/pyproject.toml

**Pandas**: Data manipulation library
- **Purpose**: Data handling for displaying job cards in tabular format
- **Use Case**: DataFrame operations for search and dashboard features

**ReportLab**: PDF generation library
- **Purpose**: Create printable job card documents
- **Components Used**: pagesizes, colors, styles, platypus (tables, paragraphs)

**SQLite3**: Database interface (Python standard library)
- **Purpose**: Database connectivity and operations
- **Note**: No external installation required

### Database

**SQLite Database File**: `job_cards.db`
- **Location**: Application root directory
- **Schema**: Managed through database.py initialization
- **Backup Consideration**: File-based storage enables simple backup strategies

### Future Integration Considerations

**Potential Additions**:
- Email service integration for sending job cards
- Cloud storage (AWS S3, Google Cloud Storage) for PDF archival
- Authentication system if multi-user access is required
- Reporting/analytics services for business intelligence