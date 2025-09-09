// Trading Bot Web Interface JavaScript

// Show notifications
function showNotification(message, type = 'info') {
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type} alert-dismissible fade show`;
    alertDiv.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    const container = document.querySelector('.container-fluid');
    container.insertBefore(alertDiv, container.firstChild.nextSibling);
    
    // Auto dismiss after 5 seconds
    setTimeout(() => {
        alertDiv.remove();
    }, 5000);
}

// Price checker
document.getElementById('checkPrice').addEventListener('click', async function() {
    const symbol = document.getElementById('priceSymbol').value.trim().toUpperCase();
    if (!symbol) {
        showNotification('Please enter a symbol', 'warning');
        return;
    }
    
    try {
        const response = await fetch(`/api/price/${symbol}`);
        const data = await response.json();
        
        if (data.error) {
            showNotification(`Error: ${data.error}`, 'danger');
            return;
        }
        
        const priceDisplay = document.getElementById('priceDisplay');
        priceDisplay.className = 'alert alert-success';
        priceDisplay.innerHTML = `<strong>${data.symbol}:</strong> $${parseFloat(data.price).toLocaleString()}`;
        priceDisplay.classList.remove('d-none');
        
    } catch (error) {
        showNotification(`Network error: ${error.message}`, 'danger');
    }
});

// Market order form
document.getElementById('marketOrderForm').addEventListener('submit', async function(e) {
    e.preventDefault();
    
    const symbol = document.getElementById('marketSymbol').value.trim().toUpperCase();
    const side = document.getElementById('marketSide').value;
    const quantity = document.getElementById('marketQuantity').value;
    
    try {
        const response = await fetch('/api/orders/market', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                symbol: symbol,
                side: side,
                quantity: quantity
            })
        });
        
        const data = await response.json();
        
        if (data.error) {
            showNotification(`Error: ${data.error}`, 'danger');
            return;
        }
        
        showNotification(`Market order placed successfully! Order ID: ${data.order.orderId}`, 'success');
        this.reset();
        refreshLogs();
        
    } catch (error) {
        showNotification(`Network error: ${error.message}`, 'danger');
    }
});

// Limit order form
document.getElementById('limitOrderForm').addEventListener('submit', async function(e) {
    e.preventDefault();
    
    const symbol = document.getElementById('limitSymbol').value.trim().toUpperCase();
    const side = document.getElementById('limitSide').value;
    const quantity = document.getElementById('limitQuantity').value;
    const price = document.getElementById('limitPrice').value;
    
    try {
        const response = await fetch('/api/orders/limit', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                symbol: symbol,
                side: side,
                quantity: quantity,
                price: price
            })
        });
        
        const data = await response.json();
        
        if (data.error) {
            showNotification(`Error: ${data.error}`, 'danger');
            return;
        }
        
        showNotification(`Limit order placed successfully! Order ID: ${data.order.orderId}`, 'success');
        this.reset();
        refreshLogs();
        refreshOpenOrders();
        
    } catch (error) {
        showNotification(`Network error: ${error.message}`, 'danger');
    }
});

// Stop-limit order form
document.getElementById('stopLimitOrderForm').addEventListener('submit', async function(e) {
    e.preventDefault();
    
    const symbol = document.getElementById('stopLimitSymbol').value.trim().toUpperCase();
    const side = document.getElementById('stopLimitSide').value;
    const quantity = document.getElementById('stopLimitQuantity').value;
    const stopPrice = document.getElementById('stopPrice').value;
    const limitPrice = document.getElementById('stopLimitPrice').value;
    
    try {
        const response = await fetch('/api/orders/stop-limit', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                symbol: symbol,
                side: side,
                quantity: quantity,
                stop_price: stopPrice,
                limit_price: limitPrice
            })
        });
        
        const data = await response.json();
        
        if (data.error) {
            showNotification(`Error: ${data.error}`, 'danger');
            return;
        }
        
        showNotification(`Stop-limit order placed successfully! Order ID: ${data.order.orderId}`, 'success');
        this.reset();
        refreshLogs();
        refreshOpenOrders();
        
    } catch (error) {
        showNotification(`Network error: ${error.message}`, 'danger');
    }
});

// OCO order form
document.getElementById('ocoOrderForm').addEventListener('submit', async function(e) {
    e.preventDefault();
    
    const symbol = document.getElementById('ocoSymbol').value.trim().toUpperCase();
    const side = document.getElementById('ocoSide').value;
    const quantity = document.getElementById('ocoQuantity').value;
    const takeProfitPrice = document.getElementById('takeProfitPrice').value;
    const stopLossPrice = document.getElementById('stopLossPrice').value;
    
    try {
        const response = await fetch('/api/orders/oco', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                symbol: symbol,
                side: side,
                quantity: quantity,
                take_profit_price: takeProfitPrice,
                stop_loss_price: stopLossPrice
            })
        });
        
        const data = await response.json();
        
        if (data.error) {
            showNotification(`Error: ${data.error}`, 'danger');
            return;
        }
        
        showNotification(`OCO orders placed successfully! TP: ${data.orders[0].orderId}, SL: ${data.orders[1].orderId}`, 'success');
        this.reset();
        refreshLogs();
        refreshOpenOrders();
        
    } catch (error) {
        showNotification(`Network error: ${error.message}`, 'danger');
    }
});

// Refresh open orders
function refreshOpenOrders() {
    const symbol = document.getElementById('priceSymbol').value.trim().toUpperCase();
    if (!symbol) return;
    
    fetch(`/api/orders/open/${symbol}`)
        .then(response => response.json())
        .then(data => {
            const container = document.getElementById('openOrdersList');
            
            if (data.error) {
                container.innerHTML = `<p class="text-danger">Error: ${data.error}</p>`;
                return;
            }
            
            if (data.orders.length === 0) {
                container.innerHTML = `<p class="text-muted">No open orders for ${symbol}</p>`;
                return;
            }
            
            const ordersHtml = data.orders.map(order => `
                <div class="order-item">
                    <small><strong>ID:</strong> ${order.orderId}</small><br>
                    <strong>${order.side}</strong> ${order.origQty} @ ${order.price}<br>
                    <span class="badge bg-secondary">${order.status}</span>
                </div>
            `).join('');
            
            container.innerHTML = ordersHtml;
        })
        .catch(error => {
            console.error('Error fetching open orders:', error);
        });
}

// Refresh logs
function refreshLogs() {
    fetch('/api/logs')
        .then(response => response.json())
        .then(data => {
            const container = document.getElementById('logsContainer');
            
            if (data.error) {
                container.innerHTML = `<p class="text-danger">Error loading logs: ${data.error}</p>`;
                return;
            }
            
            if (data.logs.length === 0) {
                container.innerHTML = '<p class="text-muted">No logs available</p>';
                return;
            }
            
            const logsHtml = data.logs.map(log => `<div>${log.trim()}</div>`).join('');
            container.innerHTML = logsHtml;
            container.scrollTop = container.scrollHeight;
        })
        .catch(error => {
            console.error('Error fetching logs:', error);
        });
}

// Event listeners for refresh buttons
document.getElementById('refreshOrders').addEventListener('click', refreshOpenOrders);
document.getElementById('refreshLogs').addEventListener('click', refreshLogs);

// Auto-refresh logs every 10 seconds
setInterval(refreshLogs, 10000);

// Initial load
document.addEventListener('DOMContentLoaded', function() {
    refreshLogs();
});