# 🏗️ BFS Document Intelligence - Architecture Diagrams

## 📐 System Architecture Overview

```mermaid
graph TB
    subgraph "Client Layer"
        A[Web Browser] --> B[React/Bootstrap Dashboard]
        C[Mobile App] --> B
    end
    
    subgraph "API Gateway Layer"
        B --> D[Flask REST API]
        D --> E[Authentication Middleware]
        E --> F[Rate Limiter]
    end
    
    subgraph "Application Layer"
        F --> G[Document Processor]
        F --> H[AI Analyzer]
        F --> I[Fraud Detector]
        G --> J[File Validator]
        H --> K[Response Handler]
    end
    
    subgraph "AWS AI Services"
        G --> L[Amazon Textract]
        H --> M[Amazon Bedrock]
        H --> N[Amazon Comprehend]
        G --> O[Amazon S3]
    end
    
    subgraph "Data Layer"
        I --> P[(MongoDB)]
        H --> Q[(Redis Cache)]
        K --> P
    end
    
    subgraph "Monitoring & Logging"
        D --> R[CloudWatch Logs]
        I --> S[Fraud Alerts]
        G --> T[Processing Metrics]
    end
    
    style A fill:#667eea,stroke:#764ba2,stroke-width:3px,color:#fff
    style B fill:#667eea,stroke:#764ba2,stroke-width:3px,color:#fff
    style D fill:#f093fb,stroke:#f5576c,stroke-width:3px,color:#fff
    style L fill:#FF9900,stroke:#232F3E,stroke-width:3px,color:#fff
    style M fill:#FF9900,stroke:#232F3E,stroke-width:3px,color:#fff
    style N fill:#FF9900,stroke:#232F3E,stroke-width:3px,color:#fff
    style O fill:#FF9900,stroke:#232F3E,stroke-width:3px,color:#fff
    style P fill:#4CAF50,stroke:#2E7D32,stroke-width:3px,color:#fff
    style Q fill:#FF5722,stroke:#D84315,stroke-width:3px,color:#fff
```

---

## 🔄 Document Processing Flow

```mermaid
sequenceDiagram
    participant User as 👤 Loan Officer
    participant UI as 🖥️ Web Dashboard
    participant API as ⚡ Flask API
    participant Processor as 📄 Document Processor
    participant Textract as 🤖 AWS Textract
    participant Comprehend as 🧠 AWS Comprehend
    participant Bedrock as 💎 AWS Bedrock
    participant FraudDet as 🛡️ Fraud Detector
    participant DB as 💾 MongoDB
    participant S3 as 📦 S3 Storage
    
    User->>UI: Upload Document
    UI->>API: POST /api/document/upload
    API->>Processor: Validate & Process
    
    Processor->>S3: Store Raw Document
    S3-->>Processor: S3 Key
    
    Processor->>Textract: Extract Text & Data
    Textract-->>Processor: OCR Results (95% confidence)
    
    Processor->>Comprehend: Classify & Extract Entities
    Comprehend-->>Processor: Document Type + Entities
    
    Processor->>DB: Store Initial Results
    DB-->>API: Document ID
    
    API->>UI: Return Document ID
    UI->>User: Show Processing Status
    
    rect rgb(240, 248, 255)
        Note over User,S3: AI Analysis Phase
        User->>UI: Request Analysis
        UI->>API: GET /api/document/analyze/{id}
        
        API->>Bedrock: Generate Summary & Insights
        Bedrock-->>API: AI Analysis Results
        
        API->>FraudDet: Calculate Risk Score
        FraudDet-->>API: Risk Score + Indicators
        
        API->>DB: Update Analysis Results
        DB-->>API: Success
        
        API->>UI: Return Complete Analysis
        UI->>User: Display Results & Recommendations
    end
    
    rect rgb(255, 240, 245)
        Note over FraudDet,DB: Fraud Detection Alert
        alt High Risk Detected
            FraudDet->>DB: Create Alert
            FraudDet->>User: 🚨 Send Alert Notification
        end
    end
```

---

## 🎯 Data Flow Architecture

```mermaid
flowchart LR
    subgraph Input["📥 Input Sources"]
        A1[PDF Documents]
        A2[Image Files]
        A3[Scanned Documents]
    end
    
    subgraph Validation["✅ Validation Layer"]
        B1[Format Check]
        B2[Size Check]
        B3[Security Scan]
    end
    
    subgraph Storage["💾 Storage Layer"]
        C1[(S3 Raw)]
        C2[(S3 Processed)]
    end
    
    subgraph Processing["⚙️ Processing Pipeline"]
        D1[OCR Extraction]
        D2[Data Structuring]
        D3[Classification]
        D4[Entity Detection]
    end
    
    subgraph AI["🤖 AI Analysis"]
        E1[Summarization]
        E2[Risk Scoring]
        E3[Insight Generation]
        E4[Recommendation Engine]
    end
    
    subgraph Database["💽 Data Persistence"]
        F1[(MongoDB Documents)]
        F2[(MongoDB Analysis)]
        F3[(Redis Cache)]
    end
    
    subgraph Output["📤 Output Layer"]
        G1[Dashboard Display]
        G2[API Response]
        G3[Alerts & Notifications]
        G4[Reports]
    end
    
    Input --> Validation
    Validation --> Storage
    Storage --> Processing
    Processing --> AI
    AI --> Database
    Database --> Output
    
    style Input fill:#e3f2fd,stroke:#1976d2,stroke-width:2px
    style Validation fill:#f3e5f5,stroke:#7b1fa2,stroke-width:2px
    style Storage fill:#e8f5e9,stroke:#388e3c,stroke-width:2px
    style Processing fill:#fff3e0,stroke:#f57c00,stroke-width:2px
    style AI fill:#fce4ec,stroke:#c2185b,stroke-width:2px
    style Database fill:#e0f2f1,stroke:#00796b,stroke-width:2px
    style Output fill:#f1f8e9,stroke:#689f38,stroke-width:2px
```

---

## 🔐 Security & Compliance Architecture

```mermaid
graph TB
    subgraph User["👥 User Access"]
        A[Loan Officer Login]
    end
    
    subgraph Auth["🔒 Authentication Layer"]
        B[JWT Authentication]
        C[Role-Based Access Control]
        D[Session Management]
    end
    
    subgraph Security["🛡️ Security Controls"]
        E[Input Validation]
        F[SQL Injection Prevention]
        G[XSS Protection]
        H[File Type Validation]
        I[Size Limit Check]
    end
    
    subgraph Encryption["🔐 Encryption"]
        J[Data at Rest - AES 256]
        K[Data in Transit - TLS 1.3]
        L[Key Management - AWS KMS]
    end
    
    subgraph Audit["📋 Audit & Compliance"]
        M[Access Logs]
        N[Processing Logs]
        O[Change History]
        P[Compliance Reports]
    end
    
    subgraph Monitoring["👁️ Monitoring"]
        Q[CloudWatch Metrics]
        R[Fraud Alerts]
        S[Performance Monitoring]
        T[Error Tracking]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
    J --> K
    K --> L
    L --> M
    M --> N
    N --> O
    O --> P
    P --> Q
    Q --> R
    R --> S
    S --> T
    
    style A fill:#3f51b5,stroke:#1a237e,stroke-width:2px,color:#fff
    style B fill:#673ab7,stroke:#4a148c,stroke-width:2px,color:#fff
    style E fill:#e91e63,stroke:#880e4f,stroke-width:2px,color:#fff
    style J fill:#ff5722,stroke:#bf360c,stroke-width:2px,color:#fff
    style M fill:#4caf50,stroke:#1b5e20,stroke-width:2px,color:#fff
    style Q fill:#ff9800,stroke:#e65100,stroke-width:2px,color:#fff
```

---

## 🚀 Deployment Architecture (AWS)

```mermaid
graph TB
    subgraph Internet["🌐 Internet"]
        A[Users/Clients]
    end
    
    subgraph AWS["☁️ AWS Cloud Infrastructure"]
        subgraph VPC["Virtual Private Cloud"]
            subgraph PublicSubnet["Public Subnet"]
                B[Application Load Balancer]
                C[NAT Gateway]
            end
            
            subgraph PrivateSubnet1["Private Subnet - AZ1"]
                D1[EC2/ECS - App Server 1]
                D2[EC2/ECS - App Server 2]
            end
            
            subgraph PrivateSubnet2["Private Subnet - AZ2"]
                E1[EC2/ECS - App Server 3]
                E2[EC2/ECS - App Server 4]
            end
            
            subgraph DataLayer["Data Layer"]
                F[(MongoDB Atlas)]
                G[(ElastiCache Redis)]
            end
        end
        
        subgraph AIServices["🤖 AI Services Region"]
            H[Amazon Textract]
            I[Amazon Comprehend]
            J[Amazon Bedrock]
        end
        
        subgraph Storage["💾 Storage Services"]
            K[S3 - Documents]
            L[S3 - Backups]
        end
        
        subgraph Monitoring["📊 Monitoring & Logging"]
            M[CloudWatch]
            N[X-Ray Tracing]
            O[CloudTrail]
        end
        
        subgraph Security["🔐 Security Services"]
            P[WAF]
            Q[Shield]
            R[KMS]
            S[Secrets Manager]
        end
    end
    
    A --> P
    P --> B
    B --> D1
    B --> D2
    B --> E1
    B --> E2
    
    D1 --> H
    D1 --> I
    D1 --> J
    D1 --> K
    D1 --> F
    D1 --> G
    
    D2 --> H
    E1 --> I
    E2 --> J
    
    D1 --> M
    D2 --> M
    E1 --> M
    E2 --> M
    
    K --> L
    
    style A fill:#42a5f5,stroke:#1976d2,stroke-width:3px,color:#fff
    style B fill:#66bb6a,stroke:#388e3c,stroke-width:3px,color:#fff
    style D1 fill:#ab47bc,stroke:#7b1fa2,stroke-width:2px,color:#fff
    style D2 fill:#ab47bc,stroke:#7b1fa2,stroke-width:2px,color:#fff
    style E1 fill:#ab47bc,stroke:#7b1fa2,stroke-width:2px,color:#fff
    style E2 fill:#ab47bc,stroke:#7b1fa2,stroke-width:2px,color:#fff
    style H fill:#ff9800,stroke:#e65100,stroke-width:2px,color:#fff
    style I fill:#ff9800,stroke:#e65100,stroke-width:2px,color:#fff
    style J fill:#ff9800,stroke:#e65100,stroke-width:2px,color:#fff
    style F fill:#4caf50,stroke:#2e7d32,stroke-width:2px,color:#fff
    style G fill:#f44336,stroke:#c62828,stroke-width:2px,color:#fff
```

---

## 🔍 Fraud Detection Pipeline

```mermaid
flowchart TB
    Start([📄 Document Received]) --> Extract[Extract Document Data]
    
    Extract --> Check1{Quality Check}
    Check1 -->|Low Confidence| Flag1[🚩 Flag: Poor Quality]
    Check1 -->|Pass| Check2[Pattern Analysis]
    
    Check2 --> Pattern1[Check Suspicious Text]
    Check2 --> Pattern2[Check Amount Patterns]
    Check2 --> Pattern3[Check Date Logic]
    
    Pattern1 --> Score1[Calculate Pattern Score]
    Pattern2 --> Score1
    Pattern3 --> Score1
    
    Score1 --> Check3{Risk Score Check}
    
    Check3 -->|Score >= 0.8| HighRisk[🔴 HIGH RISK]
    Check3 -->|0.5 <= Score < 0.8| MediumRisk[🟡 MEDIUM RISK]
    Check3 -->|Score < 0.5| LowRisk[🟢 LOW RISK]
    
    HighRisk --> Action1[Reject/Manual Review]
    MediumRisk --> Action2[Enhanced Due Diligence]
    LowRisk --> Action3[Standard Processing]
    
    Flag1 --> HighRisk
    
    Action1 --> Alert[Send Alert to Officer]
    Action2 --> Alert
    Action3 --> Process[Continue Processing]
    
    Alert --> End([End])
    Process --> End
    
    style Start fill:#4caf50,stroke:#2e7d32,stroke-width:3px,color:#fff
    style HighRisk fill:#f44336,stroke:#c62828,stroke-width:3px,color:#fff
    style MediumRisk fill:#ff9800,stroke:#e65100,stroke-width:3px,color:#fff
    style LowRisk fill:#4caf50,stroke:#2e7d32,stroke-width:3px,color:#fff
    style Alert fill:#e91e63,stroke:#880e4f,stroke-width:3px,color:#fff
    style End fill:#9e9e9e,stroke:#616161,stroke-width:3px,color:#fff
```

---

## 📊 AI Analysis Workflow

```mermaid
stateDiagram-v2
    [*] --> DocumentReceived
    
    DocumentReceived --> OCRProcessing: Initiate Processing
    
    OCRProcessing --> TextractExtraction: AWS Textract
    TextractExtraction --> DataStructuring: Parse Results
    
    DataStructuring --> Classification: Identify Type
    
    Classification --> IncomeDoc: Income Certificate
    Classification --> BankStmt: Bank Statement
    Classification --> IdentityDoc: Identity Proof
    Classification --> TaxReturn: Tax Return
    
    IncomeDoc --> ExtractIncome: Extract Salary Data
    BankStmt --> ExtractBank: Extract Transactions
    IdentityDoc --> ExtractID: Extract ID Details
    TaxReturn --> ExtractTax: Extract Tax Info
    
    ExtractIncome --> AIAnalysis
    ExtractBank --> AIAnalysis
    ExtractID --> AIAnalysis
    ExtractTax --> AIAnalysis
    
    AIAnalysis --> BedrockSummary: Generate Summary
    BedrockSummary --> ComprehendEntity: Entity Detection
    ComprehendEntity --> InsightGeneration: Create Insights
    
    InsightGeneration --> FraudCheck: Risk Assessment
    
    FraudCheck --> LowRisk: Score < 0.5
    FraudCheck --> MediumRisk: Score 0.5-0.8
    FraudCheck --> HighRisk: Score >= 0.8
    
    LowRisk --> StoreResults
    MediumRisk --> StoreResults
    HighRisk --> CreateAlert
    
    CreateAlert --> StoreResults
    
    StoreResults --> [*]
    
    note right of OCRProcessing
        Textract extracts text,
        forms, tables with
        95%+ accuracy
    end note
    
    note right of AIAnalysis
        Bedrock Claude v2
        generates intelligent
        insights
    end note
    
    note right of FraudCheck
        ML-based risk scoring
        with pattern matching
    end note
```

---

## 🎨 User Interface Flow

```mermaid
journey
    title Loan Officer Document Processing Journey
    section Document Upload
        Login to Dashboard: 5: Officer
        Navigate to Upload: 4: Officer
        Drag & Drop Document: 5: Officer
        View Upload Progress: 4: Officer, System
    section AI Processing
        Auto OCR Extraction: 5: System
        Document Classification: 5: System
        Entity Detection: 5: System
        AI Analysis: 5: System
    section Review Results
        View Dashboard Stats: 5: Officer
        Check Document Details: 5: Officer
        Review AI Insights: 5: Officer
        Assess Fraud Score: 4: Officer
    section Decision Making
        Review Recommendations: 5: Officer, System
        Check Missing Docs: 4: Officer
        Approve/Reject Loan: 5: Officer
        Generate Report: 4: System
```

---

## 🔄 Microservices Communication

```mermaid
graph LR
    subgraph Client["Client Applications"]
        A[Web Dashboard]
        B[Mobile App]
        C[Admin Portal]
    end
    
    subgraph Gateway["API Gateway Layer"]
        D[Kong/Nginx API Gateway]
        E[Load Balancer]
    end
    
    subgraph Services["Microservices"]
        F[Document Service]
        G[AI Analysis Service]
        H[Fraud Detection Service]
        I[User Management Service]
        J[Notification Service]
    end
    
    subgraph MessageQueue["Event Bus"]
        K[RabbitMQ/SQS]
    end
    
    subgraph ExternalAPIs["External Services"]
        L[AWS AI Services]
        M[Payment Gateway]
        N[SMS/Email Service]
    end
    
    A --> D
    B --> D
    C --> D
    
    D --> E
    E --> F
    E --> G
    E --> H
    E --> I
    
    F --> K
    G --> K
    H --> K
    
    K --> J
    
    F --> L
    G --> L
    H --> M
    J --> N
    
    style D fill:#667eea,stroke:#764ba2,stroke-width:2px,color:#fff
    style F fill:#f093fb,stroke:#f5576c,stroke-width:2px,color:#fff
    style G fill:#f093fb,stroke:#f5576c,stroke-width:2px,color:#fff
    style H fill:#f093fb,stroke:#f5576c,stroke-width:2px,color:#fff
    style K fill:#4facfe,stroke:#00f2fe,stroke-width:2px,color:#fff
    style L fill:#ff9800,stroke:#e65100,stroke-width:2px,color:#fff
```

---

## 📈 Scalability Architecture

```mermaid
graph TB
    subgraph Users["👥 10,000+ Concurrent Users"]
        A[User Requests]
    end
    
    subgraph CDN["🌐 Content Delivery"]
        B[CloudFront CDN]
        C[Static Assets Cache]
    end
    
    subgraph LoadBalancing["⚖️ Load Balancing"]
        D[Application Load Balancer]
        E[Auto Scaling Group]
    end
    
    subgraph AppTier["🖥️ Application Tier - Auto-scaled"]
        F1[App Server 1]
        F2[App Server 2]
        F3[App Server 3]
        F4[App Server N...]
    end
    
    subgraph Cache["⚡ Caching Layer"]
        G[Redis Cluster]
        H[ElastiCache]
    end
    
    subgraph Database["💾 Database Cluster"]
        I[(MongoDB Primary)]
        J[(MongoDB Replica 1)]
        K[(MongoDB Replica 2)]
    end
    
    subgraph Queue["📬 Message Queue"]
        L[SQS/RabbitMQ]
        M[Dead Letter Queue]
    end
    
    subgraph Workers["⚙️ Background Workers"]
        N[Worker Pool 1-10]
        O[Document Processor Workers]
        P[AI Analysis Workers]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F1
    E --> F2
    E --> F3
    E --> F4
    
    F1 --> G
    F2 --> G
    F3 --> H
    F4 --> H
    
    G --> I
    I --> J
    I --> K
    
    F1 --> L
    L --> N
    L --> O
    L --> P
    
    style A fill:#42a5f5,stroke:#1976d2,stroke-width:2px,color:#fff
    style D fill:#66bb6a,stroke:#388e3c,stroke-width:2px,color:#fff
    style F1 fill:#ab47bc,stroke:#7b1fa2,stroke-width:2px,color:#fff
    style F2 fill:#ab47bc,stroke:#7b1fa2,stroke-width:2px,color:#fff
    style F3 fill:#ab47bc,stroke:#7b1fa2,stroke-width:2px,color:#fff
    style F4 fill:#ab47bc,stroke:#7b1fa2,stroke-width:2px,color:#fff
    style G fill:#f44336,stroke:#c62828,stroke-width:2px,color:#fff
    style I fill:#4caf50,stroke:#2e7d32,stroke-width:2px,color:#fff
```

</content>
</invoke>
