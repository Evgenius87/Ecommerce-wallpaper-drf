document.addEventListener('DOMContentLoaded', function() {
    // Find all promo code generator buttons on the page
    const buttons = document.querySelectorAll('#generate-promo-code-btn');
    
    buttons.forEach(button => {
        button.addEventListener('click', generatePromoCode);
    });
    
    function generatePromoCode() {
        const chars = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_=+!:;<>?/.,|\\\'';
        let promoCode = '';
        for (let i = 0; i < 5; i++) {
            promoCode += chars.charAt(Math.floor(Math.random() * chars.length));
        }
        document.getElementById('id_promo_code').value = promoCode;
    }
});