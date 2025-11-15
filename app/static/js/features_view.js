$(document).ready(function() {
    const companySelect = $('#company');
    const categorySelect = $('#category');
    const existingFeatures = $('#existingFeatures');
    function updateCategories() {
        const company = companySelect.val();
        $.ajax({
            url: '/get_categories',
            data: { company: company },
            success: function(data) {
                
                categorySelect.empty();
                data.categories.forEach(function(category) {
                    categorySelect.append(`<option value="${category}">${category}</option>`);
                });

                
                updateFeatures();
            },
            error: function(jqXHR, textStatus, errorThrown) {
                console.error('Error fetching categories:', textStatus, errorThrown);
            }
        });
    }
    
    function updateFeatures() {
        const company = companySelect.val();
        const category = categorySelect.val();
        $.ajax({
            url: '/get_features',
            data: { company: company, category: category },
            success: function(data) {
                console.log(data)
                existingFeatures.empty();
                data.forEach(function(data) {
                    existingFeatures.append(`<option value="${data}">${data}</option>`);
                
                });

            },
            error: function(jqXHR, textStatus, errorThrown) {
                console.error('Error fetching products:', textStatus, errorThrown);
            }
        });
    }
  // Event listeners
companySelect.on('change', function() {
    updateCategories();
});

categorySelect.on('change', function() {
    updateFeatures();
});

// Initial load
updateCategories();

});