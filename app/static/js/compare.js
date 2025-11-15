$(document).ready(function() {
    const companySelect = $('#company_id_compare');
    const categorySelect = $('#category_id_compare');
    const product1Select = $('#product1_compare');
    const product2Select = $('#product2_compare');
    const compareBtn = $('#compare-btn_compare');

    function updateCategories() {
        const company = companySelect.val();
        $.ajax({
            url: '/get_categories',
            data: { company: company },
            success: function(data) {
                categorySelect.empty();
                const session_category = $('#session_category');
                if(session_category.val()!=''){
                    current_category_value=session_category.val()
                    categorySelect.append(`<option value="${current_category_value}">${current_category_value}</option>`);
                    session_category.val('')
                }
                else{
                    categorySelect.append(`<option value="all">All Categories</option>`);
                data.categories.forEach(function(category) {
                    categorySelect.append(`<option value="${category}">${category}</option>`);
                });
                }

                
                updateProducts();
            },
            error: function(jqXHR, textStatus, errorThrown) {
                console.error('Error fetching categories:', textStatus, errorThrown);
            }
        });
    }

    function updateProducts() {
        const company = companySelect.val();
        const category = categorySelect.val();
        $.ajax({
            url: '/get_products',
            data: { company: company, category: category },
            success: function(data) {
                product1Select.empty();
                product2Select.empty();
                const session_product1 = $('#session_product1');
                const session_product1_id = $('#session_product1_id');
                if(session_product1.val()!=''){
                    product1_name=session_product1.val()
                    product1_id=session_product1_id.val()
                    product1Select.append(`<option value="${product1_id}" selected>${product1_name}</option>`);
                    product2Select.append('<option value="">Select Product 2</option>');
                    data.products.forEach(function(product) {
                        product1Select.append(`<option value="${product.id}">${product.name}</option>`);
                        product2Select.append(`<option value="${product.id}">${product.name}</option>`);
                    
                    });
                    updateProductImage(product1Select, $('#product1-image'));
                    session_product1.val('')
                    }
                else{
                    product1Select.append('<option value="">Select Product 1</option>');
                    product2Select.append('<option value="">Select Product 2</option>');
                    data.products.forEach(function(product) {
                        product1Select.append(`<option value="${product.id}">${product.name}</option>`);
                        product2Select.append(`<option value="${product.id}">${product.name}</option>`);

                    })
                
                };
            },
            error: function(jqXHR, textStatus, errorThrown) {
                console.error('Error fetching products:', textStatus, errorThrown);
            }
        });
    }

    function updateProductImage(productSelect, imageContainer) {
        const productId = productSelect.val();
        if (productId) {
            $.ajax({
                url: '/get_product_image',
                data: { product_id: productId },
                success: function(data) {
                    imageContainer.html(`<img style="max-width: 100%;" src="${data.image_url}" alt="${data.product_name}">`);
                },
                error: function(jqXHR, textStatus, errorThrown) {
                    console.error('Error fetching product image:', textStatus, errorThrown);
                }
            });
        } else {
            imageContainer.empty();
        }
    }

    function compareProducts() {
        const product1Id = product1Select.val();
        const product2Id = product2Select.val();
        if (product1Id && product2Id) {
            $.ajax({
                url: '/compare_products',
                data: { product1_id: product1Id, product2_id: product2Id },
                success: function(data) {
                    $('#comparison-results').html(data);
                },
                error: function(jqXHR, textStatus, errorThrown) {
                    $('#comparison-results').html('<p>Error loading comparison results.</p>');
                    console.error('Error comparing products:', textStatus, errorThrown);
                }
            });
        } else {
            $('#comparison-results').html('<p>Please select two products to compare.</p>');
        }
    }

    // Event listeners
    companySelect.on('change', function() {
        updateCategories();
    });

    categorySelect.on('change', function() {
        updateProducts();
    });

    product1Select.on('change', function() {
        updateProductImage(product1Select, $('#product1-image'));
    });

    product2Select.on('change', function() {
        updateProductImage(product2Select, $('#product2-image'));
    });

    compareBtn.on('click', compareProducts);

    // Initial load
    updateCategories();
});