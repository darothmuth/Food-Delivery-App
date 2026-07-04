// ១. បង្កើត Function ដើម្បីទាញទិន្នន័យពី FastAPI
async function fetchRestaurants() {
    const apiUrl = 'http://127.0.0.1:8000/restaurants';
    
    try {
        const response = await fetch(apiUrl); // ហៅទៅកាន់ API
        const data = await response.json();    // បំប្លែងទិន្នន័យជា JSON
        
        displayRestaurants(data.restaurants); // បញ្ជូនទិន្នន័យទៅបង្ហាញលើ screen
    } catch (error) {
        console.error("Error fetching data:", error);
        document.getElementById('restaurant-list').innerHTML = "មិនអាចទាញទិន្នន័យបានទេ!";
    }
}

// ២. Function សម្រាប់បង្កើត HTML Element ដើម្បីបង្ហាញហាងនីមួយៗ
function displayRestaurants(restaurants) {
    const listContainer = document.getElementById('restaurant-list');
    listContainer.innerHTML = ''; // លុបអក្សរ "Loading" ចេញ

    restaurants.forEach(shop => {
        // បង្កើត Card សម្រាប់ហាងនីមួយៗ
        const card = `
            <div class="card">
                <img src="${shop.image_url}" alt="shop">
                <div class="info">
                    <h3>${shop.name}</h3>
                    <p>ប្រភេទ៖ ${shop.category}</p>
                    <p class="rating">⭐ ${shop.rating}</p>
                    <button onclick="orderNow(${shop.id})">កម្ម៉ង់ឥឡូវ</button>
                </div>
            </div>
        `;
        listContainer.innerHTML += card;
    });
}

// ៣. Function សម្រាប់ចុចប៊ូតុង កម្ម៉ង់
function orderNow(id) {
    alert("អ្នកបានជ្រើសរើសហាងដែលមាន ID: " + id);
}

// ហៅឱ្យវាដំនើរការពេលបើក Page ដំបូង
fetchRestaurants();