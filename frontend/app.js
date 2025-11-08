// Configuración
const API_BASE_URL = 'http://127.0.0.1:8000';

// Estado global
let selectedFile = null;
let processingResults = null;

// Inicialización
document.addEventListener('DOMContentLoaded', () => {
    initializeApp();
    setupEventListeners();
});

// Inicializar aplicación
async function initializeApp() {
    await checkAPIStatus();
    await checkAuthStatus();
    await loadConfiguration();
}

// Verificar estado de la API
async function checkAPIStatus() {
    const statusCard = document.getElementById('apiStatus');
    try {
        const response = await fetch(`${API_BASE_URL}/health`);
        if (response.ok) {
            const data = await response.json();
            updateStatusCard(statusCard, 'success', '✅ Conectado');
            console.log('API Health:', data);
        } else {
            updateStatusCard(statusCard, 'error', '❌ Error');
        }
    } catch (error) {
        updateStatusCard(statusCard, 'error', '❌ Desconectado');
        console.error('Error checking API:', error);
    }
}

// Verificar estado de autenticación
async function checkAuthStatus() {
    const statusCard = document.getElementById('authStatus');
    try {
        const response = await fetch(`${API_BASE_URL}/auth/token`);
        if (response.ok) {
            const data = await response.json();
            updateStatusCard(statusCard, 'success', '✅ Token Válido');
            console.log('Auth Token:', data);
        } else {
            updateStatusCard(statusCard, 'error', '⚠️ Sin Token');
        }
    } catch (error) {
        updateStatusCard(statusCard, 'error', '❌ Error');
        console.error('Error checking auth:', error);
    }
}

// Cargar configuración
async function loadConfiguration() {
    const statusCard = document.getElementById('configStatus');
    try {
        const response = await fetch(`${API_BASE_URL}/health`);
        if (response.ok) {
            const data = await response.json();
            const config = data.configuracion;
            updateStatusCard(
                statusCard, 
                'success', 
                `CUIT: ${config.cuit} | PV: ${config.punto_venta}`
            );
        }
    } catch (error) {
        updateStatusCard(statusCard, 'error', '❌ Error');
        console.error('Error loading config:', error);
    }
}

// Actualizar tarjeta de estado
function updateStatusCard(card, status, text) {
    card.className = `status-card ${status}`;
    const valueElement = card.querySelector('.status-value');
    valueElement.textContent = text;
}

// Configurar event listeners
function setupEventListeners() {
    // Upload área
    const uploadArea = document.getElementById('uploadArea');
    const fileInput = document.getElementById('fileInput');
    const selectFileBtn = document.getElementById('selectFileBtn');
    
    // Click para seleccionar archivo
    selectFileBtn.addEventListener('click', () => {
        fileInput.click();
    });
    
    uploadArea.addEventListener('click', (e) => {
        if (e.target === uploadArea || e.target.classList.contains('upload-icon') || 
            e.target.classList.contains('upload-text') || e.target.classList.contains('upload-hint')) {
            fileInput.click();
        }
    });
    
    // Drag & Drop
    uploadArea.addEventListener('dragover', (e) => {
        e.preventDefault();
        uploadArea.parentElement.classList.add('drag-over');
    });
    
    uploadArea.addEventListener('dragleave', () => {
        uploadArea.parentElement.classList.remove('drag-over');
    });
    
    uploadArea.addEventListener('drop', (e) => {
        e.preventDefault();
        uploadArea.parentElement.classList.remove('drag-over');
        const files = e.dataTransfer.files;
        if (files.length > 0) {
            handleFileSelect(files[0]);
        }
    });
    
    // File input change
    fileInput.addEventListener('change', (e) => {
        if (e.target.files.length > 0) {
            handleFileSelect(e.target.files[0]);
        }
    });
    
    // Botones de procesamiento
    document.getElementById('processBtn').addEventListener('click', processFile);
    document.getElementById('cancelBtn').addEventListener('click', cancelFileSelection);
    
    // Descargar template
    document.getElementById('downloadTemplateBtn').addEventListener('click', async (e) => {
        e.preventDefault();
        await downloadTemplate();
    });
    
    // Formulario de factura individual
    document.getElementById('individualInvoiceForm').addEventListener('submit', handleIndividualInvoice);
    
    // Botones de resultados
    document.getElementById('newProcessBtn').addEventListener('click', resetToUpload);
    document.getElementById('exportResultsBtn').addEventListener('click', exportResults);
}

// Manejar selección de archivo
function handleFileSelect(file) {
    // Validar tipo de archivo
    const validTypes = [
        'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        'application/vnd.ms-excel'
    ];
    
    if (!validTypes.includes(file.type) && !file.name.endsWith('.xlsx') && !file.name.endsWith('.xls')) {
        alert('Por favor selecciona un archivo Excel válido (.xlsx o .xls)');
        return;
    }
    
    selectedFile = file;
    
    // Mostrar información del archivo
    document.getElementById('fileName').textContent = file.name;
    document.getElementById('fileSize').textContent = formatFileSize(file.size);
    
    // Ocultar área de upload y mostrar info
    document.getElementById('uploadArea').style.display = 'none';
    document.getElementById('fileInfo').style.display = 'block';
}

// Cancelar selección de archivo
function cancelFileSelection() {
    selectedFile = null;
    document.getElementById('uploadArea').style.display = 'block';
    document.getElementById('fileInfo').style.display = 'none';
    document.getElementById('fileInput').value = '';
}

// Procesar archivo
async function processFile() {
    if (!selectedFile) return;
    
    // Mostrar pantalla de procesamiento
    document.getElementById('fileInfo').style.display = 'none';
    document.getElementById('processingInfo').style.display = 'block';
    document.getElementById('processingDetails').textContent = 'Enviando archivo al servidor...';
    
    try {
        // Crear FormData
        const formData = new FormData();
        formData.append('file', selectedFile);
        
        // Enviar a la API
        const response = await fetch(`${API_BASE_URL}/facturacion/excel`, {
            method: 'POST',
            body: formData
        });
        
        if (!response.ok) {
            throw new Error(`Error HTTP: ${response.status}`);
        }
        
        const data = await response.json();
        processingResults = data;
        
        // Mostrar resultados
        displayResults(data);
        
    } catch (error) {
        console.error('Error processing file:', error);
        alert(`Error al procesar el archivo: ${error.message}`);
        resetToUpload();
    }
}

// Mostrar resultados
function displayResults(data) {
    // Ocultar procesamiento
    document.getElementById('processingInfo').style.display = 'none';
    
    // Mostrar sección de resultados
    const resultsSection = document.getElementById('resultsSection');
    resultsSection.style.display = 'block';
    
    // Actualizar resumen
    document.getElementById('successCount').textContent = data.exitosas;
    document.getElementById('errorCount').textContent = data.fallidas;
    document.getElementById('totalCount').textContent = data.total_procesadas;
    
    // Construir tabla de resultados
    const tbody = document.getElementById('resultsTableBody');
    tbody.innerHTML = '';
    
    data.resultados.forEach(resultado => {
        const row = document.createElement('tr');
        
        const status = resultado.status === 'success' ? 'success' : 'error';
        const statusText = resultado.status === 'success' ? '✅ Exitoso' : '❌ Error';
        
        row.innerHTML = `
            <td><span class="status-badge ${status}">${statusText}</span></td>
            <td>${resultado.fila_excel || '-'}</td>
            <td>${resultado.numero_comprobante || '-'}</td>
            <td>${resultado.cae || '-'}</td>
            <td>${resultado.cae_vencimiento || '-'}</td>
            <td>${resultado.datos_cliente?.numero_documento || resultado.datos_factura?.numero_documento || '-'}</td>
            <td>${formatObservations(resultado.observaciones) || resultado.error || '-'}</td>
        `;
        
        tbody.appendChild(row);
    });
    
    // Scroll a resultados
    resultsSection.scrollIntoView({ behavior: 'smooth' });
}

// Formatear observaciones
function formatObservations(observations) {
    if (!observations || observations.length === 0) return '-';
    return observations.map(obs => `${obs.codigo}: ${obs.mensaje}`).join('; ');
}

// Resetear a pantalla de upload
function resetToUpload() {
    selectedFile = null;
    processingResults = null;
    
    document.getElementById('uploadArea').style.display = 'block';
    document.getElementById('fileInfo').style.display = 'none';
    document.getElementById('processingInfo').style.display = 'none';
    document.getElementById('resultsSection').style.display = 'none';
    document.getElementById('fileInput').value = '';
    
    window.scrollTo({ top: 0, behavior: 'smooth' });
}

// Descargar template
async function downloadTemplate() {
    try {
        const response = await fetch(`${API_BASE_URL}/facturacion/template`);
        if (!response.ok) throw new Error('Error al descargar template');
        
        const blob = await response.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = 'template_facturas.xlsx';
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        window.URL.revokeObjectURL(url);
    } catch (error) {
        console.error('Error downloading template:', error);
        alert('Error al descargar la plantilla');
    }
}

// Manejar factura individual
async function handleIndividualInvoice(e) {
    e.preventDefault();
    
    const formData = {
        numero_documento: document.getElementById('docNumber').value,
        importe_total: parseFloat(document.getElementById('totalAmount').value),
        importe_neto: parseFloat(document.getElementById('netAmount').value),
        importe_iva: parseFloat(document.getElementById('ivaAmount').value),
        concepto: 2, // Servicios
        fecha_servicio_desde: document.getElementById('serviceFrom').value.replace(/-/g, ''),
        fecha_servicio_hasta: document.getElementById('serviceTo').value.replace(/-/g, '')
    };
    
    try {
        const response = await fetch(`${API_BASE_URL}/facturacion/factura`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(formData)
        });
        
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Error al crear factura');
        }
        
        const data = await response.json();
        
        alert(`¡Factura creada exitosamente!\n\nCAE: ${data.cae}\nVencimiento: ${data.cae_vencimiento}\nNúmero: ${data.numero_comprobante}`);
        
        // Limpiar formulario
        document.getElementById('individualInvoiceForm').reset();
        
    } catch (error) {
        console.error('Error creating invoice:', error);
        alert(`Error al crear la factura: ${error.message}`);
    }
}

// Exportar resultados a CSV
function exportResults() {
    if (!processingResults) return;
    
    let csv = 'Estado,Fila Excel,N° Comprobante,CAE,Vencimiento CAE,Documento,Observaciones\n';
    
    processingResults.resultados.forEach(resultado => {
        const status = resultado.status === 'success' ? 'Exitoso' : 'Error';
        const row = [
            status,
            resultado.fila_excel || '',
            resultado.numero_comprobante || '',
            resultado.cae || '',
            resultado.cae_vencimiento || '',
            resultado.datos_cliente?.numero_documento || resultado.datos_factura?.numero_documento || '',
            (formatObservations(resultado.observaciones) || resultado.error || '').replace(/,/g, ';')
        ];
        csv += row.join(',') + '\n';
    });
    
    // Descargar CSV
    const blob = new Blob([csv], { type: 'text/csv;charset=utf-8;' });
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `resultados_facturacion_${new Date().toISOString().split('T')[0]}.csv`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    window.URL.revokeObjectURL(url);
}

// Utilidades
function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i];
}
