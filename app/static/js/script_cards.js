document.addEventListener('DOMContentLoaded', function () {
    const productGrid = document.getElementById('product-grid');
    const paginationWrapper = document.querySelector('#pagination .pagination');

    function loadPage(page, pushState = true) {
        fetch('/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-Requested-With': 'XMLHttpRequest'
            },
            body: JSON.stringify({ page: page })
        })
            .then(response => {
                if (!response.ok) {
                    throw new Error('Network response was not ok');
                }
                return response.json();
            })
            .then(data => {
                updateProductGrid(data.items);
                updatePagination(data);
                if (pushState) {
                    window.history.pushState({ page: page }, '', `?page=${page}`);
                }
            })
            .catch(error => {
                console.error('Error loading page:', error);
                window.location.href = `/?page=${page}`;
            });
    }

    function updateProductGrid(items) {
        productGrid.innerHTML = '';
        items.forEach(item => {
            const productCard =`
            <div class="col-auto product-card-new mx-2 mb-4">
                <div class="suggestion-card shadow-sm" style="width: 250px; height: 400px;">
                    <a href="/product/${ item.id }">
                        <img src="/static/uploads/${item.image}"
                            alt="${ item.name }" class="card-img-top">
                    </a>
                    <div class="label-top shadow-sm">
                        <a class="text-white" href="/handle_logo_click/${ item.company_id }">${ item.company_name }</a>
                    </div>
                    <div class="card-body">
                        <h5 class="suggestion-card-title">
                            <a target="_blank" href="/product/${ item.id }">${ item.name }</a>
                        </h5>
                        <div class="gap-2 my-1 mt-3">
                            <a href="/compare_this_product/compare/${ item.id }" class="btn btn-warning bold-btn">Compare</a>
                        </div>
                    </div>
                </div>
            </div>
            `


            productGrid.insertAdjacentHTML('beforeend', productCard);
        });
    }

    function updatePagination(data) {
        paginationWrapper.innerHTML = '';
        const startPage = Math.max(1, data.current_page - 1);
        const endPage = Math.min(startPage + 2, data.total_pages);

        if (data.current_page > 1) {
            addPaginationButton(data.current_page - 1, 'Previous');
        }

        for (let p = startPage; p <= endPage; p++) {
            addPaginationButton(p, p.toString(), p === data.current_page);
        }

        if (data.current_page < data.total_pages) {
            addPaginationButton(data.current_page + 1, 'Next');
        }
    }

    function addPaginationButton(page, text, isActive = false) {
        const button = document.createElement('li');
        button.className = `page-item${isActive ? ' active' : ''}`;
        button.innerHTML = `<a class="page-link" href="?page=${page}" data-page="${page}">${text}</a>`;
        paginationWrapper.appendChild(button);
    }

    paginationWrapper.addEventListener('click', function (event) {
        if (event.target.classList.contains('page-link')) {
            event.preventDefault();
            const page = event.target.getAttribute('data-page');
            loadPage(page);
        }
    });

    window.addEventListener('popstate', function (event) {
        const page = new URLSearchParams(window.location.search).get('page') || 1;
        loadPage(page, false);
    });
});