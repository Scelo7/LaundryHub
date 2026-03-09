document.addEventListener("DOMContentLoaded", () => {

    // Toggle password visibility
    window.togglePassword = function(el) {
        const input = el.parentElement.querySelector("input");
        input.type = input.type === "password" ? "text" : "password";
    }

    const form = document.querySelector("form");
    const submitBtn = form.querySelector("button[type='submit']");

    
});


// ADMIN DASHBOARD

document.addEventListener("DOMContentLoaded", function () {

const ctx = document.getElementById("bookingChart");

if (ctx) {

const completed = ctx.dataset.completed;
const pending = ctx.dataset.pending;
const washing = ctx.dataset.washing;

new Chart(ctx, {
type: "doughnut",
data: {
labels: ["Completed", "Pending", "Washing"],
datasets: [{
data: [completed, pending, washing],
backgroundColor: [
"#22c55e",
"#f59e0b",
"#3b82f6"
]
}]
}
});

}

});