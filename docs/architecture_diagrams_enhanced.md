# BFS Document Intelligence Platform - Architecture Diagrams

## 1. High-Level System Architecture

```mermaid
%%{init: {'theme':'base', 'themeVariables': { 'primaryColor':'#FF6B6B','primaryTextColor':'#fff','primaryBorderColor':'#C92A2A','lineColor':'#4ECDC4','secondaryColor':'#4ECDC4','tertiaryColor':'#FFE66D','fontSize':'16px'}}}%%
graph TB
    subgraph "Client Layer"
        WEB[🌐 Web Dashboard<br/>Bootstrap 5 + Chart.js]
        MOBILE[📱 Mobile App<br/>Future Integration]
        API_CLIENT[🔌 API Clients<br/>Third-party Systems]
    end

    subgraph "Application Layer"
        LB[⚖️ Load Balancer<br/>AWS ALB]
        API1[🚀 Flask API Server 1]
        API2[🚀 Flask API Server 2]
        API3[🚀 Flask API Server 3]
    end

    subgraph "Service Layer"
        DOC_PROC[📄 Document Processor<br/>OCR & Extraction]
        AI_ANALYZE[🤖 AI Analyzer<br/>GenAI Insights]
        FRAUD_DET[🛡️ Fraud Detector<br/>Risk Assessment]
        NOTIF[📧 Notification Service<br/>Email/SMS]
    end

    subgraph "AWS AI Services"
        TEXTRACT[📋 Amazon Textract<br/>Document OCR]
        COMPREHEND[🧠 Amazon Comprehend<br/>NLP Analysis]
        BEDROCK[✨ Amazon Bedrock<br/>Claude v2]
        REKOGNITION[👁️ Amazon Rekognition<br/>Image Analysis]
    end

    subgraph "Data Layer"
        S3[🗄️ Amazon S3<br/>Document Storage]
        MONGO[(🍃 MongoDB<br/>Metadata & Results)]
        REDIS[(⚡ Redis<br/>Cache Layer)]
        DDB[(📊 DynamoDB<br/>Transaction Logs)]
    end

    subgraph "Analytics & Monitoring"
        CW[📈 CloudWatch<br/>Metrics & Logs]
        QS[📊 QuickSight<br/>Business Intelligence]
        XRAY[🔍 X-Ray<br/>Distributed Tracing]
    end

    WEB --> LB
    MOBILE --> LB
    API_CLIENT --> LB
    
    LB --> API1
    LB --> API2
    LB --> API3
    
    API1 --> DOC_PROC
    API2 --> AI_ANALYZE
    API3 --> FRAUD_DET
    
    DOC_PROC --> TEXTRACT
    DOC_PROC --> COMPREHEND
    AI_ANALYZE --> BEDROCK
    FRAUD_DET --> REKOGNITION
    
    DOC_PROC --> S3
    AI_ANALYZE --> MONGO
    FRAUD_DET --> REDIS
    
    API1 --> NOTIF
    API2 --> DDB
    API3 --> CW
    
    MONGO -.-> QS
    CW -.-> XRAY
    
    style WEB fill:#FF6B6B,stroke:#C92A2A,stroke-width:3px,color:#fff
    style API1 fill:#4ECDC4,stroke:#2C7A7B,stroke-width:3px,color:#fff
    style API2 fill:#4ECDC4,stroke:#2C7A7B,stroke-width:3px,color:#fff
    style API3 fill:#4ECDC4,stroke:#2C7A7B,stroke-width:3px,color:#fff
    style TEXTRACT fill:#FF9F1C,stroke:#E67E00,stroke-width:3px,color:#fff
    style BEDROCK fill:#9B59B6,stroke:#7D3C98,stroke-width:3px,color:#fff
    style S3 fill:#3498DB,stroke:#2471A3,stroke-width:3px,color:#fff
    style MONGO fill:#00ED64,stroke:#00A849,stroke-width:3px,color:#fff
```

## 2. Document Processing Flow

```mermaid
%%{init: {'theme':'base', 'themeVariables': { 'primaryColor':'#667EEA','primaryTextColor':'#fff','primaryBorderColor':'#5A67D8','lineColor':'#48BB78','secondaryColor':'#48BB78','tertiaryColor':'#ECC94B'}}}%%
flowchart LR
    START([👤 Loan Officer<br/>Uploads Document])
    
    subgraph UPLOAD["📤 Upload Phase"]
        VAL[🔍 File Validation<br/>Type, Size, Format]
        VIRUS[🛡️ Security Scan<br/>Malware Check]
        S3UP[☁️ Upload to S3<br/>Encrypted Storage]
    end
    
    subgraph PROCESS["⚙️ Processing Phase"]
        TEXTRACT[📋 Textract OCR<br/>Text Extraction]
        PARSE[🔧 Data Parser<br/>Structure Analysis]
        ENTITY[🏷️ Entity Detection<br/>Comprehend NLP]
    end
    
    subgraph ANALYZE["🤖 AI Analysis Phase"]
        CLASSIFY[📑 Document<br/>Classification]
        EXTRACT[📊 Key Data<br/>Extraction]
        SUMMARIZE[📝 AI Summary<br/>Bedrock Claude]
        FRAUD[🚨 Fraud Detection<br/>Risk Scoring]
    end
    
    subgraph STORE["💾 Storage Phase"]
        MONGO_SAVE[(🍃 Save to MongoDB<br/>Metadata)]
        CACHE[⚡ Cache Results<br/>Redis)]
        AUDIT[📋 Audit Log<br/>DynamoDB)]
    end
    
    END([✅ Results Dashboard<br/>Loan Officer])
    
    START --> VAL
    VAL --> VIRUS
    VIRUS --> S3UP
    S3UP --> TEXTRACT
    
    TEXTRACT --> PARSE
    PARSE --> ENTITY
    ENTITY --> CLASSIFY
    
    CLASSIFY --> EXTRACT
    EXTRACT --> SUMMARIZE
    SUMMARIZE --> FRAUD
    
    FRAUD --> MONGO_SAVE
    MONGO_SAVE --> CACHE
    CACHE --> AUDIT
    AUDIT --> END
    
    style START fill:#667EEA,stroke:#5A67D8,stroke-width:4px,color:#fff
    style END fill:#48BB78,stroke:#38A169,stroke-width:4px,color:#fff
    style TEXTRACT fill:#FF6B6B,stroke:#E53E3E,stroke-width:3px,color:#fff
    style SUMMARIZE fill:#9F7AEA,stroke:#805AD5,stroke-width:3px,color:#fff
    style FRAUD fill:#F56565,stroke:#C53030,stroke-width:3px,color:#fff
```

## 3. AI/ML Pipeline Architecture

```mermaid
%%{init: {'theme':'base', 'themeVariables': { 'primaryColor':'#F093FB','primaryTextColor':'#fff','primaryBorderColor':'#D946EF','lineColor':'#10B981','secondaryColor':'#F59E0B'}}}%%
graph TD
    subgraph INPUT["📥 Input Sources"]
        PDF[📄 PDF Documents]
        IMG[🖼️ Images<br/>JPG/PNG]
        SCAN[📠 Scanned Docs]
    end
    
    subgraph OCR["🔍 OCR Pipeline"]
        PREPROCESS[🎨 Image<br/>Preprocessing]
        TEXTRACT_OCR[📋 Textract<br/>Text Detection]
        CONFIDENCE[📊 Confidence<br/>Scoring]
    end
    
    subgraph NLP["🧠 NLP Pipeline"]
        LANG_DET[🌍 Language<br/>Detection]
        ENTITY_EXT[🏷️ Entity<br/>Extraction]
        SENTIMENT[😊 Sentiment<br/>Analysis]
        KEY_PHRASE[🔑 Key Phrase<br/>Extraction]
    end
    
    subgraph GENAI["✨ GenAI Pipeline"]
        BEDROCK_CALL[🤖 Bedrock API<br/>Claude v2]
        PROMPT_ENG[📝 Prompt<br/>Engineering]
        SUMMARIZE_AI[📋 Document<br/>Summarization]
        INSIGHTS[💡 Business<br/>Insights]
    end
    
    subgraph ML["🎯 ML Pipeline"]
        FEATURE_EXT[🔧 Feature<br/>Engineering]
        FRAUD_MODEL[🛡️ Fraud Detection<br/>ML Model]
        RISK_SCORE[📈 Risk Scoring<br/>Algorithm]
        ANOMALY[⚠️ Anomaly<br/>Detection]
    end
    
    subgraph OUTPUT["📤 Output"]
        STRUCTURED[📊 Structured Data]
        SUMMARY[📝 AI Summary]
        RISK[🎯 Risk Report]
        ALERTS[🚨 Fraud Alerts]
    end
    
    PDF --> PREPROCESS
    IMG --> PREPROCESS
    SCAN --> PREPROCESS
    
    PREPROCESS --> TEXTRACT_OCR
    TEXTRACT_OCR --> CONFIDENCE
    
    CONFIDENCE --> LANG_DET
    LANG_DET --> ENTITY_EXT
    ENTITY_EXT --> SENTIMENT
    SENTIMENT --> KEY_PHRASE
    
    KEY_PHRASE --> PROMPT_ENG
    PROMPT_ENG --> BEDROCK_CALL
    BEDROCK_CALL --> SUMMARIZE_AI
    SUMMARIZE_AI --> INSIGHTS
    
    ENTITY_EXT --> FEATURE_EXT
    FEATURE_EXT --> FRAUD_MODEL
    FRAUD_MODEL --> RISK_SCORE
    RISK_SCORE --> ANOMALY
    
    INSIGHTS --> STRUCTURED
    INSIGHTS --> SUMMARY
    ANOMALY --> RISK
    ANOMALY --> ALERTS
    
    style TEXTRACT_OCR fill:#FF6B6B,stroke:#E53E3E,stroke-width:3px,color:#fff
    style BEDROCK_CALL fill:#A78BFA,stroke:#7C3AED,stroke-width:3px,color:#fff
    style FRAUD_MODEL fill:#FBBF24,stroke:#F59E0B,stroke-width:3px,color:#fff
    style ALERTS fill:#EF4444,stroke:#DC2626,stroke-width:3px,color:#fff
```

## 4. Data Flow Architecture

```mermaid
%%{init: {'theme':'base', 'themeVariables': { 'primaryColor':'#06B6D4','primaryTextColor':'#fff','primaryBorderColor':'#0891B2','lineColor':'#8B5CF6','secondaryColor':'#EC4899'}}}%%
flowchart TB
    subgraph INGESTION["📥 Data Ingestion"]
        UP1[Upload Endpoint]
        UP2[Batch Upload]
        UP3[API Integration]
    end
    
    subgraph VALIDATION["✅ Validation Layer"]
        V1[Format Check]
        V2[Size Limit]
        V3[Security Scan]
        V4[Metadata Validation]
    end
    
    subgraph STORAGE["💾 Storage Layer"]
        S3_RAW[S3 Raw Documents<br/>Encrypted at Rest]
        S3_PROC[S3 Processed Data<br/>Lifecycle Policy]
    end
    
    subgraph PROCESSING["⚙️ Processing Layer"]
        QUEUE[SQS Queue<br/>Message Buffer]
        LAMBDA[Lambda Functions<br/>Serverless Processing]
        BATCH[Batch Processing<br/>Large Files]
    end
    
    subgraph ENRICHMENT["✨ Enrichment Layer"]
        OCR_DATA[OCR Extracted Text]
        NLP_DATA[NLP Entities]
        AI_DATA[AI Insights]
        FRAUD_DATA[Fraud Scores]
    end
    
    subgraph PERSISTENCE["🗄️ Persistence Layer"]
        MONGO_META[(MongoDB<br/>Document Metadata)]
        MONGO_RESULTS[(MongoDB<br/>Processing Results)]
        DDB_AUDIT[(DynamoDB<br/>Audit Trail)]
        REDIS_CACHE[(Redis Cache<br/>Hot Data)]
    end
    
    subgraph CONSUMPTION["📊 Data Consumption"]
        DASHBOARD[Web Dashboard]
        REPORTS[PDF Reports]
        EXPORT[Data Export API]
        ANALYTICS[QuickSight Analytics]
    end
    
    UP1 --> V1
    UP2 --> V2
    UP3 --> V3
    V1 & V2 & V3 --> V4
    V4 --> S3_RAW
    
    S3_RAW --> QUEUE
    QUEUE --> LAMBDA
    QUEUE --> BATCH
    
    LAMBDA --> OCR_DATA
    LAMBDA --> NLP_DATA
    BATCH --> AI_DATA
    BATCH --> FRAUD_DATA
    
    OCR_DATA --> MONGO_META
    NLP_DATA --> MONGO_RESULTS
    AI_DATA --> MONGO_RESULTS
    FRAUD_DATA --> DDB_AUDIT
    
    MONGO_RESULTS --> REDIS_CACHE
    S3_RAW --> S3_PROC
    
    REDIS_CACHE --> DASHBOARD
    MONGO_RESULTS --> REPORTS
    MONGO_RESULTS --> EXPORT
    MONGO_META --> ANALYTICS
    
    style S3_RAW fill:#3B82F6,stroke:#2563EB,stroke-width:3px,color:#fff
    style LAMBDA fill:#F59E0B,stroke:#D97706,stroke-width:3px,color:#fff
    style REDIS_CACHE fill:#EF4444,stroke:#DC2626,stroke-width:3px,color:#fff
    style DASHBOARD fill:#10B981,stroke:#059669,stroke-width:3px,color:#fff
```

## 5. Security Architecture

```mermaid
%%{init: {'theme':'base', 'themeVariables': { 'primaryColor':'#DC2626','primaryTextColor':'#fff','primaryBorderColor':'#991B1B','lineColor':'#059669','secondaryColor':'#7C3AED'}}}%%
graph TB
    subgraph PERIMETER["🛡️ Perimeter Security"]
        WAF[AWS WAF<br/>Web Application Firewall]
        SHIELD[AWS Shield<br/>DDoS Protection]
        CLOUDFRONT[CloudFront<br/>CDN + Security]
    end
    
    subgraph AUTH["🔐 Authentication & Authorization"]
        COGNITO[Amazon Cognito<br/>User Authentication]
        IAM[AWS IAM<br/>Service Roles]
        MFA[Multi-Factor Auth<br/>2FA/OTP]
        RBAC[Role-Based Access<br/>Permissions]
    end
    
    subgraph NETWORK["🌐 Network Security"]
        VPC[Amazon VPC<br/>Isolated Network]
        NACL[Network ACLs<br/>Subnet Rules]
        SG[Security Groups<br/>Instance Firewall]
        PRIVATELINK[VPC PrivateLink<br/>Private Connectivity]
    end
    
    subgraph DATA["🔒 Data Security"]
        KMS[AWS KMS<br/>Key Management]
        ENCRYPT_REST[Encryption at Rest<br/>S3/EBS/MongoDB]
        ENCRYPT_TRANSIT[Encryption in Transit<br/>TLS 1.3]
        DLP[Data Loss Prevention<br/>Macie Scanning]
    end
    
    subgraph MONITORING["👁️ Security Monitoring"]
        GUARDDUTY[AWS GuardDuty<br/>Threat Detection]
        SECURITYHUB[Security Hub<br/>Compliance]
        CLOUDTRAIL[CloudTrail<br/>Audit Logging]
        INSPECTOR[AWS Inspector<br/>Vulnerability Scan]
    end
    
    subgraph COMPLIANCE["📋 Compliance"]
        SOC2[SOC 2 Compliance]
        PCI[PCI DSS]
        GDPR[GDPR Compliance]
        HIPAA[HIPAA Ready]
    end
    
    INTERNET((🌍 Internet)) --> WAF
    WAF --> SHIELD
    SHIELD --> CLOUDFRONT
    CLOUDFRONT --> COGNITO
    
    COGNITO --> MFA
    MFA --> RBAC
    RBAC --> IAM
    
    IAM --> VPC
    VPC --> NACL
    NACL --> SG
    SG --> PRIVATELINK
    
    PRIVATELINK --> KMS
    KMS --> ENCRYPT_REST
    KMS --> ENCRYPT_TRANSIT
    ENCRYPT_REST --> DLP
    
    DLP --> GUARDDUTY
    GUARDDUTY --> SECURITYHUB
    SECURITYHUB --> CLOUDTRAIL
    CLOUDTRAIL --> INSPECTOR
    
    INSPECTOR -.-> SOC2
    INSPECTOR -.-> PCI
    INSPECTOR -.-> GDPR
    INSPECTOR -.-> HIPAA
    
    style WAF fill:#DC2626,stroke:#991B1B,stroke-width:4px,color:#fff
    style KMS fill:#7C3AED,stroke:#6D28D9,stroke-width:3px,color:#fff
    style GUARDDUTY fill:#F59E0B,stroke:#D97706,stroke-width:3px,color:#fff
    style SOC2 fill:#10B981,stroke:#059669,stroke-width:3px,color:#fff
```

## 6. Microservices Architecture

```mermaid
%%{init: {'theme':'base', 'themeVariables': { 'primaryColor':'#8B5CF6','primaryTextColor':'#fff','primaryBorderColor':'#7C3AED','lineColor':'#14B8A6','secondaryColor':'#F97316'}}}%%
graph LR
    subgraph API_GATEWAY["🚪 API Gateway"]
        GW[Kong API Gateway<br/>Rate Limiting & Auth]
    end
    
    subgraph SERVICES["⚙️ Microservices"]
        DOC_SVC[📄 Document Service<br/>Upload & Validation]
        OCR_SVC[🔍 OCR Service<br/>Text Extraction]
        NLP_SVC[🧠 NLP Service<br/>Entity Analysis]
        AI_SVC[🤖 AI Service<br/>GenAI Processing]
        FRAUD_SVC[🛡️ Fraud Service<br/>Risk Detection]
        NOTIF_SVC[📧 Notification Service<br/>Alerts & Reports]
        USER_SVC[👤 User Service<br/>Authentication]
        ANALYTICS_SVC[📊 Analytics Service<br/>Metrics & Reports]
    end
    
    subgraph MESSAGE["📨 Message Bus"]
        KAFKA[Apache Kafka<br/>Event Streaming]
        SNS[Amazon SNS<br/>Pub/Sub]
        SQS[Amazon SQS<br/>Queue]
    end
    
    subgraph DATA_STORES["🗄️ Data Stores"]
        S3_STORE[(S3<br/>Documents)]
        MONGO_STORE[(MongoDB<br/>Metadata)]
        REDIS_STORE[(Redis<br/>Cache)]
        DDB_STORE[(DynamoDB<br/>Logs)]
    end
    
    CLIENT[👤 Client Apps] --> GW
    
    GW --> DOC_SVC
    GW --> USER_SVC
    GW --> ANALYTICS_SVC
    
    DOC_SVC --> S3_STORE
    DOC_SVC --> KAFKA
    
    KAFKA --> OCR_SVC
    KAFKA --> NLP_SVC
    KAFKA --> AI_SVC
    KAFKA --> FRAUD_SVC
    
    OCR_SVC --> SNS
    NLP_SVC --> SNS
    AI_SVC --> SNS
    FRAUD_SVC --> SQS
    
    SNS --> NOTIF_SVC
    SQS --> NOTIF_SVC
    
    OCR_SVC --> MONGO_STORE
    NLP_SVC --> MONGO_STORE
    AI_SVC --> MONGO_STORE
    FRAUD_SVC --> DDB_STORE
    
    ANALYTICS_SVC --> REDIS_STORE
    USER_SVC --> REDIS_STORE
    
    style GW fill:#8B5CF6,stroke:#7C3AED,stroke-width:4px,color:#fff
    style KAFKA fill:#14B8A6,stroke:#0D9488,stroke-width:3px,color:#fff
    style DOC_SVC fill:#F97316,stroke:#EA580C,stroke-width:3px,color:#fff
    style FRAUD_SVC fill:#EF4444,stroke:#DC2626,stroke-width:3px,color:#fff
```

## 7. Deployment Architecture (AWS)

```mermaid
%%{init: {'theme':'base', 'themeVariables': { 'primaryColor':'#FF9900','primaryTextColor':'#fff','primaryBorderColor':'#FF6600','lineColor':'#3B82F6','secondaryColor':'#10B981'}}}%%
graph TB
    subgraph REGION1["🌍 AWS Region: us-east-1"]
        subgraph AZ1["Availability Zone 1"]
            ALB1[Application<br/>Load Balancer]
            ECS1[ECS Cluster<br/>Fargate Tasks]
            NAT1[NAT Gateway]
        end
        
        subgraph AZ2["Availability Zone 2"]
            ALB2[Application<br/>Load Balancer]
            ECS2[ECS Cluster<br/>Fargate Tasks]
            NAT2[NAT Gateway]
        end
        
        subgraph AZ3["Availability Zone 3"]
            ALB3[Application<br/>Load Balancer]
            ECS3[ECS Cluster<br/>Fargate Tasks]
            NAT3[NAT Gateway]
        end
        
        subgraph SERVICES["Managed Services"]
            S3_REGION[S3 Buckets<br/>Multi-AZ]
            RDS[MongoDB Atlas<br/>Replica Set]
            ELASTIC[ElastiCache Redis<br/>Cluster Mode]
        end
    end
    
    subgraph REGION2["🌍 AWS Region: us-west-2 (DR)"]
        subgraph DR["Disaster Recovery"]
            S3_DR[S3 Cross-Region<br/>Replication]
            RDS_DR[MongoDB<br/>Backup Restore]
            LAMBDA_DR[Lambda Functions<br/>Standby]
        end
    end
    
    subgraph GLOBAL["🌎 Global Services"]
        R53[Route 53<br/>DNS & Failover]
        CF[CloudFront<br/>Global CDN]
        WAF_GLOBAL[AWS WAF<br/>Global Rules]
    end
    
    USERS((👥 Users)) --> R53
    R53 --> CF
    CF --> WAF_GLOBAL
    WAF_GLOBAL --> ALB1
    WAF_GLOBAL --> ALB2
    WAF_GLOBAL --> ALB3
    
    ALB1 --> ECS1
    ALB2 --> ECS2
    ALB3 --> ECS3
    
    ECS1 --> S3_REGION
    ECS2 --> RDS
    ECS3 --> ELASTIC
    
    S3_REGION -.->|Replication| S3_DR
    RDS -.->|Backup| RDS_DR
    ECS1 -.->|Failover| LAMBDA_DR
    
    style R53 fill:#FF9900,stroke:#FF6600,stroke-width:4px,color:#fff
    style ECS1 fill:#FF9900,stroke:#FF6600,stroke-width:3px,color:#fff
    style ECS2 fill:#FF9900,stroke:#FF6600,stroke-width:3px,color:#fff
    style ECS3 fill:#FF9900,stroke:#FF6600,stroke-width:3px,color:#fff
    style S3_DR fill:#3B82F6,stroke:#2563EB,stroke-width:3px,color:#fff
```

## 8. CI/CD Pipeline

```mermaid
%%{init: {'theme':'base', 'themeVariables': { 'primaryColor':'#2563EB','primaryTextColor':'#fff','primaryBorderColor':'#1E40AF','lineColor':'#10B981','secondaryColor':'#F59E0B'}}}%%
flowchart LR
    subgraph DEV["👨‍💻 Development"]
        CODE[💻 Write Code<br/>Local IDE]
        COMMIT[📝 Git Commit<br/>Feature Branch]
        PR[🔀 Pull Request<br/>Code Review]
    end
    
    subgraph CI["🔄 Continuous Integration"]
        TRIGGER[⚡ GitHub Actions<br/>Trigger]
        BUILD[🏗️ Build<br/>Docker Image]
        TEST[🧪 Run Tests<br/>Unit + Integration]
        SCAN[🔍 Security Scan<br/>Snyk + SonarQube]
        LINT[✅ Code Quality<br/>Linting + Format]
    end
    
    subgraph ARTIFACT["📦 Artifact Management"]
        ECR[🐳 Amazon ECR<br/>Container Registry]
        S3_ART[📦 S3 Artifacts<br/>Build Assets]
    end
    
    subgraph CD["🚀 Continuous Deployment"]
        DEV_DEPLOY[🔧 Dev Environment<br/>Auto Deploy]
        STAGE_DEPLOY[🎭 Staging Environment<br/>Approval Required]
        PROD_DEPLOY[🏭 Production<br/>Blue-Green Deploy]
    end
    
    subgraph MONITOR["📊 Monitoring"]
        HEALTH[❤️ Health Checks<br/>CloudWatch]
        ROLLBACK[↩️ Auto Rollback<br/>On Failure]
        NOTIFY[📧 Notifications<br/>Slack/Email]
    end
    
    CODE --> COMMIT
    COMMIT --> PR
    PR --> TRIGGER
    
    TRIGGER --> BUILD
    BUILD --> TEST
    TEST --> LINT
    LINT --> SCAN
    
    SCAN --> ECR
    SCAN --> S3_ART
    
    ECR --> DEV_DEPLOY
    DEV_DEPLOY --> STAGE_DEPLOY
    STAGE_DEPLOY --> PROD_DEPLOY
    
    PROD_DEPLOY --> HEALTH
    HEALTH --> ROLLBACK
    HEALTH --> NOTIFY
    
    style CODE fill:#2563EB,stroke:#1E40AF,stroke-width:3px,color:#fff
    style BUILD fill:#F59E0B,stroke:#D97706,stroke-width:3px,color:#fff
    style PROD_DEPLOY fill:#10B981,stroke:#059669,stroke-width:3px,color:#fff
    style ROLLBACK fill:#EF4444,stroke:#DC2626,stroke-width:3px,color:#fff
```

## 9. Fraud Detection Workflow

```mermaid
%%{init: {'theme':'base', 'themeVariables': { 'primaryColor':'#DC2626','primaryTextColor':'#fff','primaryBorderColor':'#991B1B','lineColor':'#F59E0B','secondaryColor':'#8B5CF6'}}}%%
stateDiagram-v2
    [*] --> DocumentReceived
    
    DocumentReceived --> InitialValidation: Upload Complete
    
    InitialValidation --> ImageAnalysis: Valid Format
    InitialValidation --> Rejected: Invalid
    
    ImageAnalysis --> TextExtraction: Image OK
    ImageAnalysis --> Flagged: Tampering Detected
    
    TextExtraction --> EntityExtraction: OCR Complete
    
    EntityExtraction --> RiskScoring: Entities Found
    
    RiskScoring --> LowRisk: Score < 30
    RiskScoring --> MediumRisk: Score 30-70
    RiskScoring --> HighRisk: Score > 70
    
    LowRisk --> AutoApproved: No Issues
    MediumRisk --> ManualReview: Human Review
    HighRisk --> DetailedInvestigation: Deep Analysis
    
    DetailedInvestigation --> Flagged: Fraud Confirmed
    DetailedInvestigation --> ManualReview: Inconclusive
    
    ManualReview --> Approved: Clean
    ManualReview --> Flagged: Issues Found
    
    AutoApproved --> [*]
    Approved --> [*]
    Flagged --> [*]
    Rejected --> [*]
    
    note right of RiskScoring
        ML Model Factors:
        • Document Quality
        • Data Consistency
        • Historical Patterns
        • Anomaly Detection
    end note
    
    note right of DetailedInvestigation
        Advanced Checks:
        • Cross-reference DBs
        • External Validation
        • Forensic Analysis
        • Expert Review
    end note
```

## 10. User Journey Flow

```mermaid
%%{init: {'theme':'base', 'themeVariables': { 'primaryColor':'#10B981','primaryTextColor':'#fff','primaryBorderColor':'#059669','lineColor':'#3B82F6','secondaryColor':'#8B5CF6'}}}%%
journey
    title Loan Officer Document Processing Journey
    section Login & Setup
      Navigate to Dashboard: 5: Officer
      Authenticate (MFA): 4: Officer
      View Pending Applications: 5: Officer
    section Document Upload
      Select Loan Application: 5: Officer
      Upload Documents (Drag & Drop): 5: Officer
      View Upload Progress: 4: Officer
      Receive Upload Confirmation: 5: Officer
    section AI Processing
      Wait for AI Analysis: 3: Officer, System
      Review Processing Status: 4: Officer
      Receive Real-time Updates: 5: Officer
    section Review Results
      View AI Summary: 5: Officer
      Check Extracted Data: 5: Officer
      Review Fraud Risk Score: 4: Officer
      Validate Key Information: 4: Officer
    section Decision Making
      Compare with Guidelines: 5: Officer
      Flag Issues (if any): 3: Officer
      Approve or Reject: 5: Officer
      Generate Report: 5: Officer
    section Follow-up
      Send Notification to Customer: 5: Officer
      Update Application Status: 5: Officer
      Archive Documents: 4: Officer
      View Analytics Dashboard: 5: Officer
```

---

## Architecture Highlights

### 🎨 Design Principles
- **Scalability**: Auto-scaling ECS/Fargate services
- **Resilience**: Multi-AZ deployment with DR
- **Security**: Defense in depth with encryption
- **Performance**: Redis caching + CDN
- **Observability**: Comprehensive monitoring

### 🚀 Key Features
- **Real-time Processing**: Sub-30 second document analysis
- **99.9% Uptime**: High availability architecture
- **AI-Powered**: Leverages AWS Bedrock Claude v2
- **Fraud Detection**: ML-based risk scoring
- **Compliance Ready**: SOC 2, PCI DSS, GDPR

### 💰 Cost Optimization
- **Serverless**: Lambda for event-driven tasks
- **Auto-scaling**: Pay only for what you use
- **S3 Lifecycle**: Automated data archival
- **Reserved Capacity**: Cost savings for predictable workloads

