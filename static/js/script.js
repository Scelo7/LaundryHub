document.addEventListener("DOMContentLoaded", () => {

    // Toggle password visibility
    window.togglePassword = function(el) {
        const input = el.parentElement.querySelector("input");
        input.type = input.type === "password" ? "text" : "password";
    }

    const form = document.querySelector("form");
    const submitBtn = form.querySelector("button[type='submit']");

    
});


