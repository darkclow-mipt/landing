document.querySelectorAll('input[name="feature-role"]').forEach((role) => {
    role.addEventListener("change", () => {
        const panel = document.getElementById(role.getAttribute("aria-controls"));
        panel.querySelector("details").open = true;
    });
});
