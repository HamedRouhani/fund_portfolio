// static/main.js

document.addEventListener('DOMContentLoaded', function() {
    console.log('📊 سیستم تحلیل صندوق‌ها راه‌اندازی شد');
    
    // Auto-refresh status after update
    const statusDiv = document.getElementById('updateStatus');
    if (statusDiv && statusDiv.innerHTML.includes('بروزرسانی کامل شد')) {
        setTimeout(() => {
            location.reload();
        }, 2000);
    }
    
    // Highlight table rows on hover
    document.querySelectorAll('.table tbody tr').forEach(row => {
        row.addEventListener('mouseenter', function() {
            this.style.backgroundColor = '#fff3cd';
        });
        row.addEventListener('mouseleave', function() {
            this.style.backgroundColor = '';
        });
    });
    
    // Confirm before export all
    document.querySelectorAll('a[href*="export-all"]').forEach(link => {
        link.addEventListener('click', function(e) {
            if (!confirm('آیا از خروجی گرفتن از تمام صندوق‌ها مطمئن هستید؟')) {
                e.preventDefault();
            }
        });
    });
});