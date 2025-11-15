$(document).ready(function() {
    const companySelect_search = $('#company_id_search');
    const categorySelect_search = $('#category_id_search');
    const searchInput = $('#advance-search-input');
    const searchForm = $('#advanced-search-form');

    let selectedCompany = 'all';
    let selectedCategory = 'all';

    function updateCategories_advance_search() {
        const company = companySelect_search.val();
        selectedCompany = company;

        $.ajax({
            url: '/get_categories',
            data: { company: company },
            success: function(data) {
                categorySelect_search.empty();
                categorySelect_search.append(`<option value="all">All Categories</option>`);
                data.categories.forEach(function(category) {
                    categorySelect_search.append(`<option value="${category}">${category}</option>`);
                });
            },
            error: function(jqXHR, textStatus, errorThrown) {
                console.error("Error fetching categories:", errorThrown);
            }
        });
    }

    function setupSearch(inputId, suggestionsContainerId) {
        const searchInput = $(`#${inputId}`);
        const suggestionsContainer = $(`#${suggestionsContainerId}`);

        searchInput.on('input', function() {
            const query = searchInput.val();

            if (query.length > 0) {
                $.ajax({
                    url: '/get_products_advance',
                    data: {
                        q: query,
                        company: selectedCompany,
                        category: selectedCategory
                    },
                    success: function(data) {
                        suggestionsContainer.empty();

                        if (data.length > 0) {
                            data.forEach(function(result) {
                                const suggestionItem = $('<div class="suggestions-item d-flex align-items-center"></div>');
                                
                                const imgElement = $('<img>')
                                    .attr('src', result.image || '/static/images/placeholder.png')
                                    .attr('alt', result.name)
                                    .css('width', '40px')
                                    .css('height', 'auto')
                                    .addClass('me-2');
                                suggestionItem.append(imgElement).append(result.name);
                                const link = $('<a></a>')
                                    .attr('href', `/product/${result.id}`)
                                    .append(suggestionItem)
                                    .addClass('dropdown-item text-muted'); 

                                suggestionsContainer.append(link);
                            });

                            suggestionsContainer.show();
                        } else {
                            suggestionsContainer.hide();
                        }
                    },
                    error: function(jqXHR, textStatus, errorThrown) {
                        console.error("Error fetching product suggestions:", errorThrown);
                    }
                });
            } else {
                suggestionsContainer.hide();
            }
        });

        $(document).on('click', function(event) {
            if (!$(event.target).closest(`.${suggestionsContainerId}`).length) {
                suggestionsContainer.hide();
            }
        });
    }

    companySelect_search.on('change', function() {
        selectedCompany = $(this).val();
        updateCategories_advance_search();
    });

    categorySelect_search.on('change', function() {
        selectedCategory = $(this).val();
    });

    setupSearch('advance-search-input', 'advance-suggestions-container');

    searchForm.on('submit', function(e) {
        e.preventDefault();
        const keyword = searchInput.val();
        window.location.href = `/search_results?company=${selectedCompany}&category=${selectedCategory}&keyword=${keyword}`;
    });

    // Initial load
    updateCategories_advance_search();
});