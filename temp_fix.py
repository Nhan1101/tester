import re

path = 'core/static/core/js/renderer.js'
with open(path, 'r', encoding='utf-8') as f:
    content = f.read()

rep1 = '''                // Switch View (Hide main product list, show sub-view)
                // Note: We stay in "Products" tab active state visually in nav
                document.getElementById('page-products').classList.add('icon-hidden'); // Main list
                
                // Reset product filter so sub-view shows all products
                filteredProductData = [...productData];
                const subSearchInputs = document.querySelectorAll('#page-product-price .search-input, #page-product-inventory .search-input, #page-product-expiry .search-input');
                subSearchInputs.forEach(i => { if(i) i.value = ''; });'''

rep2 = '''            // Show main product view
            document.getElementById('page-products').classList.remove('icon-hidden');
            
            // Reset product filter so main view shows all products
            filteredProductData = [...productData];
            const mainSearch = document.querySelector('#page-products .search-input');
            if (mainSearch) mainSearch.value = '';
            
            renderProducts(); // Refresh'''

content = re.sub(
    r'                // Switch View \(Hide main product list, show sub-view\)\s+// Note: We stay in "Products" tab active state visually in nav\s+document\.getElementById\(\'page-products\'\)\.classList\.add\(\'icon-hidden\'\); // Main list',
    rep1,
    content
)

content = re.sub(
    r'            // Show main product view\s+document\.getElementById\(\'page-products\'\)\.classList\.remove\(\'icon-hidden\'\);\s+renderProducts\(\); // Refresh',
    rep2,
    content
)

# And for Issue 2: update handlePostSave
rep3 = '''    function handlePostSave(type, id) {
        // ALWAYS REFERSH PRODUCT DATA TO UPDATE INVENTORY & EXPIRY
        fetch('/api/products/')
            .then(res => res.json())
            .then(data => {
                const rows = Array.isArray(data) ? data : (data.results || []);
                productData = rows.map(item => ({ ...item, id: item.id || item.code }));
                
                let searchInputSelector = '';
                let renderFunc = null;
                let dataList = null;
                let keys = [];

                if (type === 'products') {
                    searchInputSelector = '#page-products .search-input';
                    renderFunc = renderProducts;
                    dataList = productData;
                    keys = ['id', 'name'];
                } else if (type === 'customers') {
                    searchInputSelector = '#page-customers .search-input';
                    renderFunc = renderCustomers;
                    dataList = customerData;
                    keys = ['code', 'name', 'phone'];
                } else if (type === 'suppliers') {
                    searchInputSelector = '#page-suppliers .search-input';
                    renderFunc = renderSuppliers;
                    dataList = supplierData;
                    keys = ['code', 'name', 'phone'];
                } else if (type === 'sales') {
                    searchInputSelector = '#page-pos .search-input';
                    renderFunc = renderSales;
                    dataList = salesData;
                    keys = ['id', 'customer', 'phone'];
                } else if (type === 'imports') {
                    searchInputSelector = '#page-import .search-input';
                    renderFunc = renderImports;
                    dataList = importData;
                    keys = ['id', 'supplier', 'phone'];
                }

                // If user was searching for a product, preserve it
                if (type === 'products' || type === 'sales' || type === 'imports') {
                   // When doing sales/imports, the product stock changes, so update it in view
                   filteredProductData = [...productData];
                   renderProducts();
                   renderProductInventoryManagement();
                   renderProductExpiryManagement();
                }

                const input = document.querySelector(searchInputSelector);
                if (input && type) {
                    input.value = id;
                    const keyword = id;
                    const filtered = filterData(dataList, keyword, keys);

                    if (type === 'products') filteredProductData = filtered;
                    else if (type === 'customers') filteredCustomerData = filtered;
                    else if (type === 'suppliers') filteredSupplierData = filtered;
                    else if (type === 'sales') filteredSalesData = filtered;
                    else if (type === 'imports') filteredImportData = filtered;

                    if (renderFunc) renderFunc();
                }
            });
    }'''

content = re.sub(
    r'    function handlePostSave\(type, id\) \{[\s\S]*?if \(renderFunc\) renderFunc\(\);\s+\}\s+\}',
    rep3,
    content
)

with open(path, 'w', encoding='utf-8') as f:
    f.write(content)
print('Done!')
