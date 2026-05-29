// API endpoint — Update this to your Railway URL after deploying the bot
const API_URL = 'https://null-clan-bot-production.up.railway.app';

// Form submission handler
document.getElementById('applicationForm').addEventListener('submit', async function(e) {
    e.preventDefault();

    const submitBtn = document.querySelector('.submit-btn');
    submitBtn.disabled = true;
    submitBtn.querySelector('span').textContent = 'SUBMITTING...';

    const formData = {
        role: document.getElementById('role').value,
        age: parseInt(document.getElementById('age').value),
        findUs: document.getElementById('findUs').value,
        whyJoin: document.getElementById('whyJoin').value,
        hours: parseInt(document.getElementById('hours').value),
        discord: document.getElementById('discord').value,
        steamId: document.getElementById('steamId').value
    };

    try {
        const response = await fetch(`${API_URL}/api/apply`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(formData)
        });

        if (!response.ok) throw new Error('Failed to submit');

        document.getElementById('applicationForm').style.display = 'none';
        document.getElementById('successMessage').classList.add('show');
    } catch (err) {
        submitBtn.disabled = false;
        submitBtn.querySelector('span').textContent = 'SUBMIT APPLICATION';
        alert('Failed to submit application. Please try again.');
    }
});

// Smooth scroll for anchor links
document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function(e) {
        e.preventDefault();
        const target = document.querySelector(this.getAttribute('href'));
        if (target) {
            target.scrollIntoView({ behavior: 'smooth', block: 'start' });
        }
    });
});

// Intersection Observer for fade-in animations
const observerOptions = {
    threshold: 0.1,
    rootMargin: '0px 0px -50px 0px'
};

const observer = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
        if (entry.isIntersecting) {
            entry.target.style.opacity = '1';
            entry.target.style.transform = 'translateY(0)';
        }
    });
}, observerOptions);

// Animate elements on scroll
document.querySelectorAll('.about-card, .form-group').forEach(el => {
    el.style.opacity = '0';
    el.style.transform = 'translateY(20px)';
    el.style.transition = 'all 0.6s ease';
    observer.observe(el);
});
