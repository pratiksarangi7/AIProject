## Architecture Diagram

```mermaid
graph TD
    %% Define Styles
    classDef fileStyle fill:#f9f,stroke:#333,stroke-width:2px;
    classDef scriptStyle fill:#bbf,stroke:#333,stroke-width:2px;
    classDef apiStyle fill:#f96,stroke:#333,stroke-width:2px;
    classDef emailStyle fill:#9f9,stroke:#333,stroke-width:2px;

    %% Elements
    A[client_requirements.txt]:::fileStyle
    B[.env File]:::fileStyle
    
    subgraph ScriptContainer [Python Script: client_requirements_analyzer.py]
        C[read_requirement_file]:::scriptStyle
        D[analyze_requirements_with_gemini]:::scriptStyle
        E[format_email_body]:::scriptStyle
        F[send_email]:::scriptStyle
    end

    G((Google Gemini API)):::apiStyle
    H((Gmail SMTP Server)):::emailStyle
    I[Recipient Inbox]:::fileStyle

    %% Data Flows & Dependency Injection
    B -.->|Loads keys into| C
    B -.->|Loads keys into| D
    B -.->|Loads keys into| F

    A -->|1. Reads raw text| C
    C -->|2. Passes clean string| D
    D <==>|3. Prompt & Response| G
    D -->|4. Passes analysis text| E
    E -->|5. Builds structured body| F
    F ==>|6. Secure Login & Transmit| H
    H -->|7. Delivers report| I