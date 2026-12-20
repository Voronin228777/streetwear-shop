document.addEventListener('DOMContentLoaded', function () {
    const form = document.querySelector('form.review-form');
    if (!form) return;

    const text = form.querySelector('textarea[name="text"]');
    const rating = form.querySelector('select[name="rating"]');
    const submit = form.querySelector('button[type="submit"]');

    function validate() {
        const ok = text.value.trim().length >= 10 && rating.value !== '';
        submit.disabled = !ok;
    }

    text.addEventListener('input', validate);
    rating.addEventListener('change', validate);
    validate();
});