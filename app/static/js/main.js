
document.addEventListener("DOMContentLoaded", () => {
    // Подсветка активной страницы
    const currentPath = window.location.pathname;
    const navLinks = document.querySelectorAll(".nav-link");

    navLinks.forEach(link => {
        const linkPath = new URL(link.href).pathname;

        link.classList.remove("active");

        if (linkPath === currentPath) {
            link.classList.add("active");
        }
    });

    // Поиск и фильтрация операций
    const searchInput = document.getElementById("transactionSearch");
    const typeFilter = document.getElementById("typeFilter");
    const categoryFilter = document.getElementById("categoryFilter");
    const transactionRows = document.querySelectorAll(".transactions-table-row");

    if (!searchInput || !typeFilter || !categoryFilter || transactionRows.length === 0) {
        return;
    }

    function filterTransactions() {
        const searchValue = searchInput.value.trim().toLowerCase();
        const selectedType = typeFilter.value;
        const selectedCategory = categoryFilter.value;

        transactionRows.forEach(row => {
            const name = row.children[0].textContent.toLowerCase();
            const category = row.children[1].textContent.trim();
            const type = row.dataset.type;

            const matchesSearch = name.includes(searchValue);
            const matchesType = selectedType === "all" || type === selectedType;
            const matchesCategory = selectedCategory === "all" || category === selectedCategory;

            row.style.display =
                matchesSearch && matchesType && matchesCategory ? "" : "none";
        });
    }

    searchInput.addEventListener("input", filterTransactions);
    typeFilter.addEventListener("change", filterTransactions);
    categoryFilter.addEventListener("change", filterTransactions);
});
