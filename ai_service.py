# ai_service.py
import os
import random
from typing import Optional, Dict, List


class AIService:
    def __init__(self):
        # Try to get API key from environment
        self.api_key = os.getenv("DEEPSEEK_API_KEY", "").strip()

        # If not in environment, try to read from .env file directly
        if not self.api_key.startswith("sk-"):
            try:
                with open(".env", "r") as f:
                    for line in f:
                        if line.strip().startswith("DEEPSEEK_API_KEY="):
                            self.api_key = line.split("=", 1)[1].strip()
                            break
            except FileNotFoundError:
                pass  # .env file doesn't exist

        print("=" * 60)
        if self.api_key.startswith("sk-"):
            print(f"✅ Found API key: {self.api_key[:10]}...")
            print("💡 To enable real AI: Add credits at https://platform.deepseek.com/")
        else:
            print(f"🤖 Using Mock Mode (No API key found)")
        print("=" * 60)

        self.has_ai = bool(self.api_key and self.api_key.startswith("sk-"))
        self._client = None
        self._model = "deepseek-coder"
        self._balance_issue = False

        # Only try to setup real client if we have a valid key
        if self.has_ai:
            self._setup_client()
        else:
            print("🚀 Running in Enhanced Mock Mode")
            print("✅ All features available with smart mock responses")

    def _setup_client(self):
        """Setup the DeepSeek client - only called if valid API key exists"""
        if not self.has_ai:
            return

        try:
            from openai import OpenAI

            print("🔧 Initializing DeepSeek client...")

            self._client = OpenAI(
                api_key=self.api_key,
                base_url="https://api.deepseek.com"
            )

            print("✅ DeepSeek AI Client Initialized")

            # Test the connection
            try:
                print("🔧 Testing API connection...")
                test_response = self._client.chat.completions.create(
                    model=self._model,
                    messages=[{"role": "user", "content": "test"}],
                    max_tokens=5
                )
                print("✅ API Connection Verified")
                print("💰 Account has sufficient credits")
                self.has_ai = True
                self._balance_issue = False

            except Exception as test_error:
                error_str = str(test_error)
                print(f"⚠️ API Test Failed: {error_str}")

                if "Insufficient Balance" in error_str or "402" in error_str:
                    print("💳 INSUFFICIENT BALANCE DETECTED")
                    print("👉 Falling back to Enhanced Mock Mode")
                    self._balance_issue = True
                    self.has_ai = False
                else:
                    print("👉 Falling back to Enhanced Mock Mode")
                    self._client = None
                    self.has_ai = False

        except ImportError:
            print("❌ OpenAI library not installed")
            print("👉 Falling back to Enhanced Mock Mode")
            self._client = None
            self.has_ai = False
        except Exception as e:
            print(f"❌ Setup Failed: {e}")
            print("👉 Falling back to Enhanced Mock Mode")
            self._client = None
            self.has_ai = False

    async def generate_response(
            self,
            message: str,
            context: str = "",
            language: str = "python"
    ) -> str:
        """Generate AI response with DeepSeek or smart mock"""

        # Use real AI if available and no balance issues
        if self.has_ai and self._client and not self._balance_issue:
            try:
                return await self._generate_real_response(message, context, language)
            except Exception as e:
                print(f"⚠️ Real AI failed, falling back to mock: {e}")

        # Otherwise use smart mock response
        print("🤖 Generating smart mock response...")
        return self._smart_mock_response(message, context, language)

    async def _generate_real_response(self, message: str, context: str, language: str) -> str:
        """Generate real AI response"""
        prompt = self._build_prompt(message, context, language)

        print(f"🔧 Calling DeepSeek API for {language}...")

        response = self._client.chat.completions.create(
            model=self._model,
            messages=[
                {
                    "role": "system",
                    "content": "You are DevMate AI, an expert coding assistant. Provide clear, practical code solutions with explanations."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.7,
            max_tokens=2000
        )

        ai_response = response.choices[0].message.content
        print(f"✅ Generated real AI response ({len(ai_response)} chars)")
        return ai_response

    def _smart_mock_response(self, message: str, context: str, language: str) -> str:
        """Generate intelligent mock responses based on the query"""

        message_lower = message.lower().strip()

        # Check for common programming questions and provide appropriate responses
        if any(word in message_lower for word in ["hello", "hi", "hey"]):
            return self._greeting_response(message, language)

        elif any(word in message_lower for word in ["factorial", "recursive", "recursion"]):
            return self._factorial_example(message, language)

        elif any(word in message_lower for word in ["sort", "bubble", "quick", "merge", "algorithm"]):
            return self._sorting_example(message, language)

        elif any(word in message_lower for word in ["fibonacci", "sequence"]):
            return self._fibonacci_example(message, language)

        elif any(word in message_lower for word in ["api", "rest", "endpoint", "flask", "fastapi"]):
            return self._api_example(message, language)

        elif any(word in message_lower for word in ["database", "sql", "query", "mongodb"]):
            return self._database_example(message, language)

        else:
            return self._general_coding_example(message, language)

    def _greeting_response(self, message: str, language: str) -> str:
        """Response for greetings"""
        greetings = [
            "Hello! I'm DevMate AI, your coding assistant.",
            "Hi there! Ready to help with your coding questions.",
            "Hey! How can I assist you with your code today?",
        ]

        greeting = random.choice(greetings)

        response_lines = [
            f"# {greeting}",
            "",
            "🤖 **DevMate AI Assistant** (Mock Mode)",
            "",
            "I'm currently running in **enhanced mock mode**. Here's what I can help you with:",
            "",
            "## Available Features (Mock Mode):",
            "- **Code examples** for common programming tasks",
            "- **Algorithm implementations** with explanations",
            "- **Best practices** and coding patterns",
            "- **Debugging tips** and common solutions",
            "",
            "## To Enable Real AI:",
            "1. Add credits at: https://platform.deepseek.com/",
            "2. Make sure your API key starts with `sk-`",
            "3. Restart the server",
            "",
            "## Your Question:",
            f"> {message}",
            "",
            f"**Language:** {language}",
            "",
            "---",
            "",
            f"Would you like to see an example of what I can do in {language}?",
        ]

        return "\n".join(response_lines)

    def _factorial_example(self, message: str, language: str) -> str:
        """Factorial calculation example"""
        if language == "python":
            code = """def factorial(n: int) -> int:
    \"\"\"Calculate factorial of a number

    Args:
        n: Non-negative integer

    Returns:
        Factorial of n

    Raises:
        ValueError: If n is negative
    \"\"\"
    if n < 0:
        raise ValueError("Factorial is not defined for negative numbers")
    if n == 0:
        return 1

    # Recursive approach
    return n * factorial(n - 1)

# Alternative: Iterative approach
def factorial_iterative(n: int) -> int:
    \"\"\"Iterative factorial implementation\"\"\"
    if n < 0:
        raise ValueError("Factorial is not defined for negative numbers")

    result = 1
    for i in range(1, n + 1):
        result *= i
    return result

# Example usage
if __name__ == "__main__":
    try:
        num = 5
        print(f"Factorial of {num} (recursive): {factorial(num)}")
        print(f"Factorial of {num} (iterative): {factorial_iterative(num)}")

        # Test edge cases
        print(f"Factorial of 0: {factorial(0)}")

    except ValueError as e:
        print(f"Error: {e}")"""

        elif language == "javascript":
            code = """// Factorial function in JavaScript
function factorial(n) {
    /**
     * Calculate factorial of a number
     * @param {number} n - Non-negative integer
     * @returns {number} Factorial of n
     * @throws {Error} If n is negative
     */
    if (n < 0) {
        throw new Error("Factorial is not defined for negative numbers");
    }
    if (n === 0) {
        return 1;
    }

    // Recursive approach
    return n * factorial(n - 1);
}

// Alternative: Iterative approach
function factorialIterative(n) {
    if (n < 0) {
        throw new Error("Factorial is not defined for negative numbers");
    }

    let result = 1;
    for (let i = 1; i <= n; i++) {
        result *= i;
    }
    return result;
}

// Example usage
try {
    const num = 5;
    console.log(`Factorial of ${num} (recursive): ${factorial(num)}`);
    console.log(`Factorial of ${num} (iterative): ${factorialIterative(num)}`);

    // Test edge cases
    console.log(`Factorial of 0: ${factorial(0)}`);

} catch (error) {
    console.error(`Error: ${error.message}`);
}"""

        else:
            code = f"""// Factorial implementation in {language}
// (Adapt this pattern to your specific language)

function factorial(n) {{
    if (n < 0) {{
        throw new Error("Factorial not defined for negative numbers");
    }}
    if (n == 0) {{
        return 1;
    }}
    return n * factorial(n - 1);
}}

// Example usage
result = factorial(5);"""

        response_lines = [
            "# Factorial Implementation",
            "",
            f"🤖 **DevMate AI** generated this {language} code based on your query about factorials.",
            "",
            "## Understanding Factorial",
            "- **Factorial of n** (n!) = n × (n-1) × (n-2) × ... × 1",
            "- **Base case**: 0! = 1",
            "- **Recursive definition**: n! = n × (n-1)!",
            "",
            "## Key Concepts Demonstrated:",
            "1. **Recursion** - Function calling itself",
            "2. **Base case** - Stopping condition",
            "3. **Error handling** - Validating inputs",
            "4. **Iterative alternative** - Loop-based approach",
            "",
            "## Your Question:",
            f"> {message}",
            "",
            "## Implementation:",
            f"```{language}",
            code,
            "```",
            "",
            "## Time Complexity:",
            "- **Recursive**: O(n) time, O(n) space (call stack)",
            "- **Iterative**: O(n) time, O(1) space",
            "",
            "## Best Practices:",
            "- Always validate input parameters",
            "- Consider stack overflow for large n in recursive approach",
            "- Use iterative approach for better performance with large numbers",
            "",
            "---",
            "",
            "💡 **With real AI enabled**, I could:",
            "- Optimize this further for your specific use case",
            "- Add memoization for repeated calculations",
            "- Generate performance benchmarks",
            "- Create test cases for edge conditions",
        ]

        return "\n".join(response_lines)

    def _sorting_example(self, message: str, language: str) -> str:
        """Sorting algorithm example"""
        if language == "python":
            code = """# Various sorting algorithms in Python

def bubble_sort(arr):
    \"\"\"Bubble Sort - Simple but inefficient\"\"\"
    n = len(arr)
    for i in range(n):
        # Last i elements are already sorted
        for j in range(0, n - i - 1):
            if arr[j] > arr[j + 1]:
                arr[j], arr[j + 1] = arr[j + 1], arr[j]
    return arr

def quick_sort(arr):
    \"\"\"Quick Sort - Efficient divide and conquer\"\"\"
    if len(arr) <= 1:
        return arr

    pivot = arr[len(arr) // 2]
    left = [x for x in arr if x < pivot]
    middle = [x for x in arr if x == pivot]
    right = [x for x in arr if x > pivot]

    return quick_sort(left) + middle + quick_sort(right)

def merge_sort(arr):
    \"\"\"Merge Sort - Stable O(n log n) sorting\"\"\"
    if len(arr) <= 1:
        return arr

    mid = len(arr) // 2
    left = merge_sort(arr[:mid])
    right = merge_sort(arr[mid:])

    return merge(left, right)

def merge(left, right):
    \"\"\"Merge two sorted arrays\"\"\"
    result = []
    i = j = 0

    while i < len(left) and j < len(right):
        if left[i] < right[j]:
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1

    result.extend(left[i:])
    result.extend(right[j:])
    return result

# Built-in Python sorting (most efficient)
def python_sort(arr):
    \"\"\"Using Python's built-in Timsort\"\"\"
    return sorted(arr)

# Example usage
if __name__ == "__main__":
    numbers = [64, 34, 25, 12, 22, 11, 90]

    print(f"Original array: {numbers}")
    print(f"Bubble Sort: {bubble_sort(numbers.copy())}")
    print(f"Quick Sort: {quick_sort(numbers.copy())}")
    print(f"Merge Sort: {merge_sort(numbers.copy())}")
    print(f"Python Sort: {python_sort(numbers.copy())}")"""

        else:
            code = f"""// Sorting algorithms in {language}

function bubbleSort(arr) {{
    // Simple bubble sort implementation
    let n = arr.length;
    for (let i = 0; i < n; i++) {{
        for (let j = 0; j < n - i - 1; j++) {{
            if (arr[j] > arr[j + 1]) {{
                // Swap elements
                let temp = arr[j];
                arr[j] = arr[j + 1];
                arr[j + 1] = temp;
            }}
        }}
    }}
    return arr;
}}

// Example usage
let numbers = [64, 34, 25, 12, 22, 11, 90];
console.log("Original:", numbers);
console.log("Sorted:", bubbleSort([...numbers]));"""

        response_lines = [
            "# Sorting Algorithms",
            "",
            f"🤖 **DevMate AI** generated sorting algorithm examples in {language}.",
            "",
            "## Algorithm Comparison:",
            "| Algorithm | Time Complexity | Space Complexity | Best For |",
            "|-----------|----------------|------------------|----------|",
            "| **Bubble Sort** | O(n²) | O(1) | Small datasets, educational |",
            "| **Quick Sort** | O(n log n) average | O(log n) | General purpose |",
            "| **Merge Sort** | O(n log n) | O(n) | Stable sorting, linked lists |",
            "| **Built-in** | O(n log n) | Varies | Production use |",
            "",
            "## Your Question:",
            f"> {message}",
            "",
            "## Implementation Examples:",
            f"```{language}",
            code,
            "```",
            "",
            "## When to Use Which:",
            "- **Small arrays (< 100 items)**: Bubble/Insertion sort",
            "- **General sorting**: Quick sort or built-in",
            "- **Stable sorting required**: Merge sort",
            "- **Almost sorted data**: Insertion sort",
            "- **Large datasets**: Built-in optimized sort",
            "",
            "## Performance Tips:",
            "1. Always profile with your actual data",
            "2. Consider memory constraints",
            "3. Use built-in sorts for production",
            "4. Implement custom sorts only for specific needs",
            "",
            "---",
            "",
            "💡 **Real AI could:**",
            "- Analyze your specific data patterns",
            "- Recommend the optimal algorithm",
            "- Generate benchmarks for your use case",
            "- Help optimize memory usage",
        ]

        return "\n".join(response_lines)

    def _api_example(self, message: str, language: str) -> str:
        """API implementation example"""
        if language == "python":
            code = """# REST API Example with FastAPI
from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

app = FastAPI(title="Example API", version="1.0.0")

# Data models
class Item(BaseModel):
    id: int
    name: str
    description: Optional[str] = None
    price: float
    in_stock: bool = True

class ItemCreate(BaseModel):
    name: str
    description: Optional[str] = None
    price: float
    in_stock: bool = True

# In-memory database
items_db = []
next_id = 1

@app.get("/")
async def root():
    \"\"\"Root endpoint\"\"\"
    return {
        "message": "Welcome to Example API",
        "version": "1.0.0",
        "endpoints": ["/items", "/items/{id}", "/health"]
    }

@app.get("/health")
async def health_check():
    \"\"\"Health check endpoint\"\"\"
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "items_count": len(items_db)
    }

@app.get("/items", response_model=List[Item])
async def get_items(skip: int = 0, limit: int = 100):
    \"\"\"Get all items with pagination\"\"\"
    return items_db[skip:skip + limit]

@app.get("/items/{item_id}", response_model=Item)
async def get_item(item_id: int):
    \"\"\"Get item by ID\"\"\"
    for item in items_db:
        if item.id == item_id:
            return item
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Item not found"
    )

@app.post("/items", response_model=Item, status_code=status.HTTP_201_CREATED)
async def create_item(item: ItemCreate):
    \"\"\"Create new item\"\"\"
    global next_id
    new_item = Item(id=next_id, **item.dict())
    items_db.append(new_item)
    next_id += 1
    return new_item

@app.put("/items/{item_id}", response_model=Item)
async def update_item(item_id: int, item_update: ItemCreate):
    \"\"\"Update existing item\"\"\"
    for i, item in enumerate(items_db):
        if item.id == item_id:
            updated_item = Item(id=item_id, **item_update.dict())
            items_db[i] = updated_item
            return updated_item
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Item not found"
    )

@app.delete("/items/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_item(item_id: int):
    \"\"\"Delete item\"\"\"
    global items_db
    initial_length = len(items_db)
    items_db = [item for item in items_db if item.id != item_id]

    if len(items_db) == initial_length:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Item not found"
        )

# Run with: uvicorn main:app --reload"""

        elif language == "javascript":
            code = """// Express.js API Example
const express = require('express');
const app = express();
const PORT = process.env.PORT || 3000;

// Middleware
app.use(express.json());

// In-memory database
let items = [];
let nextId = 1;

// Data model
class Item {
    constructor(name, description, price, inStock = true) {
        this.id = nextId++;
        this.name = name;
        this.description = description;
        this.price = price;
        this.inStock = inStock;
        this.createdAt = new Date();
    }
}

// Root endpoint
app.get('/', (req, res) => {
    res.json({
        message: 'Welcome to Example API',
        version: '1.0.0',
        endpoints: ['/items', '/items/:id', '/health']
    });
});

// Health check
app.get('/health', (req, res) => {
    res.json({
        status: 'healthy',
        timestamp: new Date().toISOString(),
        itemsCount: items.length
    });
});

// Get all items
app.get('/items', (req, res) => {
    const { skip = 0, limit = 100 } = req.query;
    const result = items.slice(parseInt(skip), parseInt(skip) + parseInt(limit));
    res.json(result);
});

// Get item by ID
app.get('/items/:id', (req, res) => {
    const item = items.find(i => i.id === parseInt(req.params.id));
    if (!item) {
        return res.status(404).json({ error: 'Item not found' });
    }
    res.json(item);
});

// Create item
app.post('/items', (req, res) => {
    const { name, description, price, inStock } = req.body;

    if (!name || !price) {
        return res.status(400).json({ error: 'Name and price are required' });
    }

    const newItem = new Item(name, description, price, inStock);
    items.push(newItem);
    res.status(201).json(newItem);
});

// Update item
app.put('/items/:id', (req, res) => {
    const index = items.findIndex(i => i.id === parseInt(req.params.id));
    if (index === -1) {
        return res.status(404).json({ error: 'Item not found' });
    }

    const { name, description, price, inStock } = req.body;
    items[index] = { ...items[index], name, description, price, inStock };
    res.json(items[index]);
});

// Delete item
app.delete('/items/:id', (req, res) => {
    const initialLength = items.length;
    items = items.filter(i => i.id !== parseInt(req.params.id));

    if (items.length === initialLength) {
        return res.status(404).json({ error: 'Item not found' });
    }

    res.status(204).send();
});

// Error handling middleware
app.use((err, req, res, next) => {
    console.error(err.stack);
    res.status(500).json({ error: 'Something went wrong!' });
});

// Start server
app.listen(PORT, () => {
    console.log(`Server running on port ${PORT}`);
});"""

        else:
            code = f"""// API example for {language}
// This is a conceptual example - adapt to your specific framework

// Example API endpoint structure
app.get('/api/data', (req, res) => {{
    res.json({{
        message: 'API endpoint example',
        data: {{ /* your data here */ }}
    }});
}});

app.post('/api/data', (req, res) => {{
    const data = req.body;
    // Process data
    res.status(201).json({{
        message: 'Data created',
        id: 123
    }});
}});"""

        response_lines = [
            "# REST API Implementation",
            "",
            f"🤖 **DevMate AI** generated a complete REST API example in {language}.",
            "",
            "## Your Question:",
            f"> {message}",
            "",
            "## Key API Concepts Demonstrated:",
            "1. **RESTful endpoints** (GET, POST, PUT, DELETE)",
            "2. **Data validation** and error handling",
            "3. **Pagination** for list endpoints",
            "4. **Status codes** (200, 201, 404, etc.)",
            "5. **JSON responses** with consistent structure",
            "6. **Health check** endpoint",
            "",
            "## Complete API Implementation:",
            f"```{language}",
            code,
            "```",
            "",
            "## API Structure:",
            "```",
            "GET    /           → API info",
            "GET    /health     → Health status",
            "GET    /items      → List items (with pagination)",
            "GET    /items/{id} → Get specific item",
            "POST   /items      → Create new item",
            "PUT    /items/{id} → Update item",
            "DELETE /items/{id} → Delete item",
            "```",
            "",
            "## Best Practices Included:",
            "- **Input validation** - Check required fields",
            "- **Error handling** - Proper HTTP status codes",
            "- **Pagination** - Prevent large data transfers",
            "- **Consistent responses** - Same structure for all endpoints",
            "- **Health checks** - Monitor API status",
            "",
            "## Next Steps for Production:",
            "1. Add database integration (PostgreSQL, MongoDB)",
            "2. Implement authentication (JWT, OAuth)",
            "3. Add rate limiting",
            "4. Implement logging",
            "5. Add API documentation (Swagger/OpenAPI)",
            "",
            "---",
            "",
            "💡 **With real AI enabled**, I could:",
            "- Generate database schemas",
            "- Create authentication systems",
            "- Add automated testing",
            "- Optimize API performance",
            "- Generate OpenAPI documentation",
        ]

        return "\n".join(response_lines)

    def _fibonacci_example(self, message: str, language: str) -> str:
        """Fibonacci sequence example"""
        if language == "python":
            code = """def fibonacci(n: int) -> int:
    \"\"\"Get nth Fibonacci number\"\"\"
    if n <= 0:
        raise ValueError("n must be positive")
    if n <= 2:
        return 1

    a, b = 1, 1
    for _ in range(2, n):
        a, b = b, a + b
    return b

# Memoized version for efficiency
def fibonacci_memo(n: int, memo={}) -> int:
    if n in memo:
        return memo[n]
    if n <= 2:
        return 1

    memo[n] = fibonacci_memo(n-1, memo) + fibonacci_memo(n-2, memo)
    return memo[n]

# Generate sequence
def fibonacci_sequence(n: int) -> list:
    \"\"\"Generate first n Fibonacci numbers\"\"\"
    sequence = []
    a, b = 0, 1
    for _ in range(n):
        sequence.append(a)
        a, b = b, a + b
    return sequence

# Test
print("First 10 Fibonacci numbers:")
print(fibonacci_sequence(10))
print(f"\\n10th Fibonacci: {fibonacci(10)}")"""

        else:
            code = f"""// Fibonacci sequence in {language}
function fibonacci(n) {{
    if (n <= 0) throw new Error("n must be positive");
    if (n <= 2) return 1;

    let a = 1, b = 1;
    for (let i = 2; i < n; i++) {{
        [a, b] = [b, a + b];
    }}
    return b;
}}

// Example usage
console.log("10th Fibonacci:", fibonacci(10));"""

        return self._wrap_example("Fibonacci Sequence", message, language, code)

    def _database_example(self, message: str, language: str) -> str:
        """Database interaction example"""
        if language == "python":
            code = """# Database example with SQLAlchemy
from sqlalchemy import create_engine, Column, Integer, String, Float
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

Base = declarative_base()

class Product(Base):
    __tablename__ = 'products'

    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    description = Column(String(500))
    price = Column(Float, nullable=False)
    category = Column(String(50))

    def __repr__(self):
        return f"<Product(id={self.id}, name='{self.name}')>"

# Database setup
engine = create_engine('sqlite:///example.db')
Base.metadata.create_all(engine)
Session = sessionmaker(bind=engine)

# CRUD operations
def create_product(session, name, description, price, category):
    product = Product(
        name=name,
        description=description,
        price=price,
        category=category
    )
    session.add(product)
    session.commit()
    return product

def get_products(session, category=None):
    query = session.query(Product)
    if category:
        query = query.filter(Product.category == category)
    return query.all()

def update_product_price(session, product_id, new_price):
    product = session.query(Product).get(product_id)
    if product:
        product.price = new_price
        session.commit()
    return product

def delete_product(session, product_id):
    product = session.query(Product).get(product_id)
    if product:
        session.delete(product)
        session.commit()
    return product

# Example usage
if __name__ == "__main__":
    session = Session()

    # Create
    laptop = create_product(session, "Laptop", "Gaming laptop", 1299.99, "Electronics")

    # Read
    products = get_products(session, "Electronics")
    print("Electronics products:", products)

    # Update
    update_product_price(session, laptop.id, 1199.99)

    # Delete
    delete_product(session, laptop.id)"""

        else:
            code = f"""// Database example for {language}
// This is a conceptual example - adapt to your specific database library

class DatabaseConnection {{
    constructor(config) {{
        this.config = config;
        this.connected = false;
    }}

    async connect() {{
        // Connect to database
        this.connected = true;
        return this;
    }}

    async query(sql, params = []) {{
        // Execute SQL query
        return {{ rows: [], rowCount: 0 }};
    }}

    async close() {{
        this.connected = false;
    }}
}}

// Example usage
const db = new DatabaseConnection({{ host: 'localhost', database: 'test' }});
await db.connect();
const result = await db.query('SELECT * FROM users');
console.log(result.rows);"""

        return self._wrap_example("Database Operations", message, language, code)

    def _general_coding_example(self, message: str, language: str) -> str:
        """General coding example for other questions"""
        examples = [
            ("Function to reverse a string",
             f"""def reverse_string(s: str) -> str:
    \"\"\"Reverse a string efficiently\"\"\"
    return s[::-1]

# Alternative: Using reversed()
def reverse_string_alt(s: str) -> str:
    return ''.join(reversed(s))

# Test
text = "Hello, World!"
print(f"Original: {{text}}")
print(f"Reversed: {{reverse_string(text)}})"""),

            ("Find maximum value in array",
             f"""def find_max(arr):
    \"\"\"Find maximum value in array\"\"\"
    if not arr:
        raise ValueError("Array cannot be empty")

    max_val = arr[0]
    for num in arr[1:]:
        if num > max_val:
            max_val = num
    return max_val

# Alternative: Using built-in
def find_max_builtin(arr):
    return max(arr) if arr else None

# Test
numbers = [3, 7, 2, 9, 1]
print(f"Array: {{numbers}}")
print(f"Maximum: {{find_max(numbers)}})"""),

            ("Check if string is palindrome",
             f"""def is_palindrome(s: str) -> bool:
    \"\"\"Check if string is palindrome (case-insensitive)\"\"\"
    s = s.lower().replace(" ", "")
    return s == s[::-1]

# Alternative: Two-pointer approach
def is_palindrome_two_pointer(s: str) -> bool:
    s = s.lower().replace(" ", "")
    left, right = 0, len(s) - 1

    while left < right:
        if s[left] != s[right]:
            return False
        left += 1
        right -= 1
    return True

# Test
test_strings = ["racecar", "hello", "A man a plan a canal Panama"]
for test in test_strings:
    print(f"'{{test}}' is palindrome: {{is_palindrome(test)}})""")
        ]

        import random
        title, code = random.choice(examples)

        response_lines = [
            f"# Coding Example: {title}",
            "",
            f"🤖 **DevMate AI** generated this {language} example based on your question.",
            "",
            "## Your Question:",
            f"> {message}",
            "",
            "## Here's a practical coding example:",
            "",
            f"```{language}",
            code,
            "```",
            "",
            "## Key Concepts Demonstrated:",
            "1. **Problem-solving approach** - Breaking down the task",
            "2. **Multiple solutions** - Showing different approaches",
            "3. **Testing** - Example usage with test cases",
            "4. **Best practices** - Clean, readable code",
            "",
            "## Learning Points:",
            "- Always consider edge cases (empty inputs, etc.)",
            "- Compare different algorithmic approaches",
            "- Write tests to verify correctness",
            "- Optimize for readability first, performance second",
            "",
            "## To Get Specific Help:",
            f"Be more specific about what you need! For example:",
            f"- \"How do I implement [specific feature] in {language}?\"",
            "- \"What's the best way to handle [specific scenario]?\"",
            "- \"Show me an example of [specific pattern]\"",
            "",
            "---",
            "",
            "💡 **Enable real AI for:**",
            "- Custom solutions for your exact problem",
            "- Debugging help with your specific code",
            "- Performance optimization",
            "- Architecture recommendations",
            "- Security best practices",
            "",
            f"**Status:** 🤖 Mock Mode | **To enable AI:** Add credits at https://platform.deepseek.com/",
        ]

        return "\n".join(response_lines)

    def _wrap_example(self, title: str, message: str, language: str, code: str) -> str:
        """Wrap example code in consistent format"""
        response_lines = [
            f"# {title}",
            "",
            f"🤖 **DevMate AI** generated this {language} example.",
            "",
            "## Your Question:",
            f"> {message}",
            "",
            "## Implementation:",
            f"```{language}",
            code,
            "```",
            "",
            "## Key Features:",
            "- Clean, production-ready code",
            "- Proper error handling",
            f"- Best practices for {language}",
            "- Example usage included",
            "",
            "---",
            "",
            "💡 **Enable real AI for:**",
            "- Custom database schema design",
            "- Query optimization",
            "- Connection pooling setup",
            "- Migration strategies",
            "",
            "**Status:** 🤖 Enhanced Mock Mode",
        ]

        return "\n".join(response_lines)

    def _build_prompt(self, message: str, context: str, language: str) -> str:
        """Build prompt for real AI"""
        prompt_parts = []
        if context:
            prompt_parts.append(f"## Context\n{context}")
        prompt_parts.append(f"## Question\n**Language:** {language}\n**Request:** {message}")
        prompt_parts.append("## Instructions\nProvide a clear, working solution with explanations.")
        return "\n\n".join(prompt_parts)

    def get_status(self) -> Dict[str, any]:
        """Get current AI service status"""
        return {
            "enabled": self.has_ai and not self._balance_issue,
            "provider": "DeepSeek" if self.api_key.startswith("sk-") else None,
            "model": self._model if self.has_ai else None,
            "mode": "real" if self.has_ai and not self._balance_issue else "enhanced_mock",
            "api_key_valid": self.api_key.startswith("sk-"),
            "balance_issue": self._balance_issue,
            "message": "Ready" if self.has_ai and not self._balance_issue else
            "Add credits to DeepSeek" if self._balance_issue else
            "Enhanced Mock Mode (No API key)"
        }


# Create global instance
ai_service = AIService()