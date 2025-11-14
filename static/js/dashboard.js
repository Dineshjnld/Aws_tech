// Dashboard JavaScript functionality
class DocumentIntelligenceDashboard {
    constructor() {
        this.apiBaseUrl = '/api';
        this.currentSection = 'dashboard';
        this.charts = {};
        
        this.init();
    }

    init() {
        this.setupEventListeners();
        this.loadDashboardData();
        this.setupFileUpload();
    }

    setupEventListeners() {
        // Navigation
        document.querySelectorAll('.nav-link').forEach(link => {
            link.addEventListener('click', (e) => {
                e.preventDefault();
                const section = link.getAttribute('href').substring(1);
                this.showSection(section);
            });
        });

        // File input change
        document.getElementById('fileInput').addEventListener('change', (e) => {
            this.handleFileSelection(e.target.files);
        });

        // Document search
        document.getElementById('documentSearch')?.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                this.searchDocuments();
            }
        });

        // Smart search
        document.getElementById('smartSearchQuery')?.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                this.performSmartSearch();
            }
        });
    }

    showSection(sectionName) {
        // Hide all sections
        document.querySelectorAll('.section').forEach(section => {
            section.style.display = 'none';
        });

        // Show selected section
        const targetSection = document.getElementById(sectionName);
        if (targetSection) {
            targetSection.style.display = 'block';
            this.currentSection = sectionName;
        }

        // Update navigation
        document.querySelectorAll('.nav-link').forEach(link => {
            link.classList.remove('active');
        });
        document.querySelector(`[href="#${sectionName}"]`)?.classList.add('active');

        // Load section-specific data
        this.loadSectionData(sectionName);
    }

    async loadDashboardData() {
        try {
            const response = await axios.get(`${this.apiBaseUrl}/dashboard/stats`);
            if (response.data.status === 'success') {
                this.updateDashboardStats(response.data.data);
                this.createCharts(response.data.data);
            }
        } catch (error) {
            console.error('Failed to load dashboard data:', error);
            this.showNotification('Failed to load dashboard data', 'error');
        }
    }

    updateDashboardStats(stats) {
        document.getElementById('totalDocuments').textContent = stats.total_documents || 0;
        document.getElementById('processedToday').textContent = stats.processed_today || 0;
        document.getElementById('avgConfidence').textContent = 
            `${Math.round((stats.average_confidence || 0) * 100)}%`;
        
        const highRiskCount = stats.risk_distribution?.high || 0;
        document.getElementById('highRiskCount').textContent = highRiskCount;
    }

    createCharts(stats) {
        this.createDocumentTypesChart(stats.document_types || {});
        this.createRiskDistributionChart(stats.risk_distribution || {});
        this.createProcessingTrendsChart(stats.processing_trends || []);
    }

    createDocumentTypesChart(documentTypes) {
        const ctx = document.getElementById('documentTypesChart');
        if (!ctx) return;

        if (this.charts.documentTypes) {
            this.charts.documentTypes.destroy();
        }

        const labels = Object.keys(documentTypes).map(type => 
            type.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase())
        );
        const data = Object.values(documentTypes);

        this.charts.documentTypes = new Chart(ctx, {
            type: 'doughnut',
            data: {
                labels: labels,
                datasets: [{
                    data: data,
                    backgroundColor: [
                        '#667eea', '#764ba2', '#f093fb', '#f5576c',
                        '#4facfe', '#00f2fe', '#43e97b', '#38f9d7'
                    ]
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    legend: {
                        position: 'bottom'
                    }
                }
            }
        });
    }

    createRiskDistributionChart(riskDistribution) {
        const ctx = document.getElementById('riskDistributionChart');
        if (!ctx) return;

        if (this.charts.riskDistribution) {
            this.charts.riskDistribution.destroy();
        }

        this.charts.riskDistribution = new Chart(ctx, {
            type: 'bar',
            data: {
                labels: ['Low Risk', 'Medium Risk', 'High Risk'],
                datasets: [{
                    label: 'Documents',
                    data: [
                        riskDistribution.low || 0,
                        riskDistribution.medium || 0,
                        riskDistribution.high || 0
                    ],
                    backgroundColor: ['#28a745', '#ffc107', '#dc3545']
                }]
            },
            options: {
                responsive: true,
                scales: {
                    y: {
                        beginAtZero: true
                    }
                }
            }
        });
    }

    createProcessingTrendsChart(trends) {
        const ctx = document.getElementById('processingTrendsChart');
        if (!ctx) return;

        if (this.charts.processingTrends) {
            this.charts.processingTrends.destroy();
        }

        this.charts.processingTrends = new Chart(ctx, {
            type: 'line',
            data: {
                labels: trends.map(t => t.date),
                datasets: [{
                    label: 'Documents Processed',
                    data: trends.map(t => t.count),
                    borderColor: '#667eea',
                    backgroundColor: 'rgba(102, 126, 234, 0.1)',
                    tension: 0.4,
                    fill: true
                }]
            },
            options: {
                responsive: true,
                scales: {
                    y: {
                        beginAtZero: true
                    }
                }
            }
        });
    }

    setupFileUpload() {
        const uploadArea = document.getElementById('uploadArea');
        const fileInput = document.getElementById('fileInput');

        // Drag and drop functionality
        uploadArea.addEventListener('dragover', (e) => {
            e.preventDefault();
            uploadArea.classList.add('dragover');
        });

        uploadArea.addEventListener('dragleave', () => {
            uploadArea.classList.remove('dragover');
        });

        uploadArea.addEventListener('drop', (e) => {
            e.preventDefault();
            uploadArea.classList.remove('dragover');
            this.handleFileSelection(e.dataTransfer.files);
        });

        uploadArea.addEventListener('click', () => {
            fileInput.click();
        });
    }

    async handleFileSelection(files) {
        if (files.length === 0) return;

        const progressContainer = document.getElementById('uploadProgress');
        const progressList = document.getElementById('progressList');
        
        progressContainer.style.display = 'block';
        progressList.innerHTML = '';

        for (let file of files) {
            await this.uploadFile(file, progressList);
        }
    }

    async uploadFile(file, progressContainer) {
        const progressItem = document.createElement('div');
        progressItem.className = 'mb-3';
        progressItem.innerHTML = `
            <div class="d-flex justify-content-between mb-1">
                <span>${file.name}</span>
                <span class="processing-status status-processing">Processing...</span>
            </div>
            <div class="progress">
                <div class="progress-bar" role="progressbar" style="width: 0%"></div>
            </div>
        `;
        progressContainer.appendChild(progressItem);

        const progressBar = progressItem.querySelector('.progress-bar');
        const status = progressItem.querySelector('.processing-status');

        try {
            const formData = new FormData();
            formData.append('file', file);

            // Simulate progress
            let progress = 0;
            const progressInterval = setInterval(() => {
                progress += 10;
                progressBar.style.width = `${Math.min(progress, 90)}%`;
            }, 200);

            const response = await axios.post(`${this.apiBaseUrl}/document/upload`, formData, {
                headers: {
                    'Content-Type': 'multipart/form-data'
                }
            });

            clearInterval(progressInterval);
            progressBar.style.width = '100%';

            if (response.data.status === 'success') {
                status.textContent = 'Completed';
                status.className = 'processing-status status-completed';
                
                // Auto-analyze the document
                setTimeout(() => {
                    this.analyzeUploadedDocument(response.data.data.document_id);
                }, 1000);
            } else {
                throw new Error(response.data.message);
            }

        } catch (error) {
            status.textContent = 'Error';
            status.className = 'processing-status status-error';
            progressBar.classList.add('bg-danger');
            this.showNotification(`Upload failed: ${error.message}`, 'error');
        }
    }

    async analyzeUploadedDocument(documentId) {
        try {
            const response = await axios.get(`${this.apiBaseUrl}/document/analyze/${documentId}`);
            if (response.data.status === 'success') {
                this.showNotification('Document analyzed successfully', 'success');
                // Refresh dashboard data
                this.loadDashboardData();
            }
        } catch (error) {
            console.error('Analysis failed:', error);
        }
    }

    async loadSectionData(sectionName) {
        switch (sectionName) {
            case 'documents':
                this.loadDocumentLibrary();
                break;
            case 'analysis':
                // Load recent analysis results
                break;
            case 'fraud':
                this.loadFraudDetectionData();
                break;
        }
    }

    async loadDocumentLibrary() {
        try {
            // This would load documents based on current filters
            const typeFilter = document.getElementById('documentTypeFilter')?.value || '';
            const riskFilter = document.getElementById('riskLevelFilter')?.value || '';
            
            // For now, show sample documents
            this.displaySampleDocuments();
            
        } catch (error) {
            console.error('Failed to load document library:', error);
        }
    }

    displaySampleDocuments() {
        const documentList = document.getElementById('documentList');
        if (!documentList) return;

        const sampleDocuments = [
            {
                id: 'doc_001',
                name: 'Income Certificate - John Doe',
                type: 'income_certificate',
                confidence: 0.95,
                riskLevel: 'low',
                uploadDate: '2024-01-15',
                status: 'processed'
            },
            {
                id: 'doc_002',
                name: 'Bank Statement - Jane Smith',
                type: 'bank_statement',
                confidence: 0.87,
                riskLevel: 'medium',
                uploadDate: '2024-01-14',
                status: 'processed'
            },
            {
                id: 'doc_003',
                name: 'PAN Card - Mike Johnson',
                type: 'identity_proof',
                confidence: 0.76,
                riskLevel: 'high',
                uploadDate: '2024-01-13',
                status: 'flagged'
            }
        ];

        documentList.innerHTML = sampleDocuments.map(doc => `
            <div class="document-card">
                <div class="row align-items-center">
                    <div class="col-md-4">
                        <h6 class="mb-1">${doc.name}</h6>
                        <small class="text-muted">${doc.type.replace(/_/g, ' ').toUpperCase()}</small>
                    </div>
                    <div class="col-md-2">
                        <span class="badge ${this.getConfidenceBadgeClass(doc.confidence)}">
                            ${Math.round(doc.confidence * 100)}% Confidence
                        </span>
                    </div>
                    <div class="col-md-2">
                        <span class="risk-${doc.riskLevel}">
                            <i class="fas fa-shield-alt me-1"></i>
                            ${doc.riskLevel.toUpperCase()} RISK
                        </span>
                    </div>
                    <div class="col-md-2">
                        <small class="text-muted">${doc.uploadDate}</small>
                    </div>
                    <div class="col-md-2">
                        <button class="btn btn-sm btn-outline-primary" onclick="dashboard.viewDocument('${doc.id}')">
                            <i class="fas fa-eye me-1"></i>View
                        </button>
                    </div>
                </div>
            </div>
        `).join('');
    }

    getConfidenceBadgeClass(confidence) {
        if (confidence >= 0.9) return 'bg-success';
        if (confidence >= 0.7) return 'bg-warning';
        return 'bg-danger';
    }

    async analyzeDocument() {
        const documentId = document.getElementById('analysisDocumentId')?.value;
        if (!documentId) {
            this.showNotification('Please enter a document ID', 'warning');
            return;
        }

        try {
            const response = await axios.get(`${this.apiBaseUrl}/document/analyze/${documentId}`);
            if (response.data.status === 'success') {
                this.displayAnalysisResults(response.data.data);
            } else {
                this.showNotification(response.data.message, 'error');
            }
        } catch (error) {
            this.showNotification('Analysis failed', 'error');
        }
    }

    displayAnalysisResults(analysisData) {
        const resultsContainer = document.getElementById('analysisResults');
        if (!resultsContainer) return;

        resultsContainer.innerHTML = `
            <div class="card">
                <div class="card-header">
                    <h5 class="mb-0">
                        <i class="fas fa-brain me-2"></i>
                        AI Analysis Results - Document ${analysisData.document_id}
                    </h5>
                </div>
                <div class="card-body">
                    <div class="row">
                        <div class="col-md-6">
                            <h6>Risk Assessment</h6>
                            <div class="risk-${analysisData.risk_level} mb-3">
                                <i class="fas fa-shield-alt me-2"></i>
                                ${analysisData.risk_level.toUpperCase()} RISK 
                                (Score: ${(analysisData.fraud_score * 100).toFixed(1)}%)
                            </div>
                            
                            <h6>Key Insights</h6>
                            <ul class="list-group list-group-flush">
                                ${analysisData.analysis?.key_insights?.map(insight => 
                                    `<li class="list-group-item">${insight}</li>`
                                ).join('') || '<li class="list-group-item">No insights available</li>'}
                            </ul>
                        </div>
                        <div class="col-md-6">
                            <h6>Recommendations</h6>
                            <ul class="list-group list-group-flush">
                                ${analysisData.analysis?.recommendations?.map(rec => 
                                    `<li class="list-group-item">${rec}</li>`
                                ).join('') || '<li class="list-group-item">No recommendations available</li>'}
                            </ul>
                        </div>
                    </div>
                </div>
            </div>
        `;
    }

    async performSmartSearch() {
        const query = document.getElementById('smartSearchQuery')?.value;
        if (!query) {
            this.showNotification('Please enter a search query', 'warning');
            return;
        }

        try {
            const response = await axios.post(`${this.apiBaseUrl}/documents/search`, { query });
            if (response.data.status === 'success') {
                this.displaySearchResults(response.data.data);
            } else {
                this.showNotification(response.data.message, 'error');
            }
        } catch (error) {
            this.showNotification('Search failed', 'error');
        }
    }

    displaySearchResults(searchData) {
        const resultsContainer = document.getElementById('searchResults');
        if (!resultsContainer) return;

        if (searchData.results && searchData.results.length > 0) {
            resultsContainer.innerHTML = `
                <div class="card">
                    <div class="card-header">
                        <h6 class="mb-0">Search Results (${searchData.total_count} found)</h6>
                    </div>
                    <div class="card-body">
                        ${searchData.results.map(result => `
                            <div class="border-bottom pb-3 mb-3">
                                <h6>${result.document_type || 'Unknown Type'}</h6>
                                <p class="text-muted">${result.summary || 'No summary available'}</p>
                                <small class="text-success">Relevance: ${(result.relevance_score * 100).toFixed(1)}%</small>
                            </div>
                        `).join('')}
                    </div>
                </div>
            `;
        } else {
            resultsContainer.innerHTML = `
                <div class="alert alert-info">
                    <i class="fas fa-info-circle me-2"></i>
                    No documents found matching your query.
                </div>
            `;
        }
    }

    setSearchQuery(query) {
        const searchInput = document.getElementById('smartSearchQuery');
        if (searchInput) {
            searchInput.value = query;
        }
    }

    async loadFraudDetectionData() {
        // Load fraud detection overview
        const fraudContainer = document.getElementById('fraudDetectionResults');
        if (!fraudContainer) return;

        fraudContainer.innerHTML = `
            <div class="row">
                <div class="col-md-4">
                    <div class="card border-danger">
                        <div class="card-header bg-danger text-white">
                            <h6 class="mb-0">High Risk Documents</h6>
                        </div>
                        <div class="card-body">
                            <div class="display-4 text-danger">3</div>
                            <small class="text-muted">Require immediate attention</small>
                        </div>
                    </div>
                </div>
                <div class="col-md-4">
                    <div class="card border-warning">
                        <div class="card-header bg-warning text-dark">
                            <h6 class="mb-0">Medium Risk Documents</h6>
                        </div>
                        <div class="card-body">
                            <div class="display-4 text-warning">7</div>
                            <small class="text-muted">Under review</small>
                        </div>
                    </div>
                </div>
                <div class="col-md-4">
                    <div class="card border-success">
                        <div class="card-header bg-success text-white">
                            <h6 class="mb-0">Low Risk Documents</h6>
                        </div>
                        <div class="card-body">
                            <div class="display-4 text-success">45</div>
                            <small class="text-muted">Cleared for processing</small>
                        </div>
                    </div>
                </div>
            </div>
            
            <div class="row mt-4">
                <div class="col-12">
                    <div class="card">
                        <div class="card-header">
                            <h6 class="mb-0">Recent Fraud Alerts</h6>
                        </div>
                        <div class="card-body">
                            <div class="alert alert-danger">
                                <strong>Critical Alert:</strong> Document doc_003 shows signs of tampering. Immediate manual review required.
                            </div>
                            <div class="alert alert-warning">
                                <strong>Warning:</strong> Unusual pattern detected in bank statement doc_005. Cross-verification recommended.
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        `;
    }

    viewDocument(documentId) {
        // This would open a detailed view of the document
        this.showNotification(`Opening document ${documentId}`, 'info');
    }

    searchDocuments() {
        const searchTerm = document.getElementById('documentSearch')?.value;
        this.showNotification(`Searching for: ${searchTerm}`, 'info');
        // Implement search functionality
    }

    showNotification(message, type = 'info') {
        // Create a toast notification
        const toast = document.createElement('div');
        toast.className = `alert alert-${type === 'error' ? 'danger' : type} alert-dismissible fade show position-fixed`;
        toast.style.top = '70px';
        toast.style.right = '20px';
        toast.style.zIndex = '9999';
        toast.innerHTML = `
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        `;
        
        document.body.appendChild(toast);
        
        // Auto-remove after 5 seconds
        setTimeout(() => {
            if (toast.parentNode) {
                toast.parentNode.removeChild(toast);
            }
        }, 5000);
    }
}

// Global functions for HTML onclick handlers
function showSection(sectionName) {
    dashboard.showSection(sectionName);
}

function analyzeDocument() {
    dashboard.analyzeDocument();
}

function performSmartSearch() {
    dashboard.performSmartSearch();
}

function setSearchQuery(query) {
    dashboard.setSearchQuery(query);
}

function searchDocuments() {
    dashboard.searchDocuments();
}

// Initialize dashboard when page loads
let dashboard;
document.addEventListener('DOMContentLoaded', function() {
    dashboard = new DocumentIntelligenceDashboard();
});
