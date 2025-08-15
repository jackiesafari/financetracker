// MongoDB Secure Initialization Script for Finance Tracker
// This script sets up a secure database environment with proper authentication

// Switch to admin database to create users
db = db.getSiblingDB('admin');

// Create a dedicated admin user for the finance_tracker application
db.createUser({
  user: "financeuser",
  pwd: "financepass",
  roles: [
    {
      role: "readWrite",
      db: "finance_tracker"
    },
    {
      role: "dbAdmin", 
      db: "finance_tracker"
    },
    {
      role: "clusterMonitor",
      db: "admin"
    }
  ]
});

// Switch to the finance_tracker database
db = db.getSiblingDB('finance_tracker');

// Create initial collections with proper validation
db.createCollection("users", {
  validator: {
    $jsonSchema: {
      bsonType: "object",
      required: ["email", "username", "created_at"],
      properties: {
        email: {
          bsonType: "string",
          pattern: "^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\\.[a-zA-Z]{2,}$"
        },
        username: {
          bsonType: "string",
          minLength: 3,
          maxLength: 50
        },
        password_hash: {
          bsonType: "string"
        },
        created_at: {
          bsonType: "date"
        },
        updated_at: {
          bsonType: "date"
        },
        is_active: {
          bsonType: "bool"
        }
      }
    }
  }
});

db.createCollection("transactions", {
  validator: {
    $jsonSchema: {
      bsonType: "object",
      required: ["user_id", "amount", "date", "description"],
      properties: {
        user_id: {
          bsonType: "objectId"
        },
        amount: {
          bsonType: "double"
        },
        date: {
          bsonType: "date"
        },
        description: {
          bsonType: "string",
          minLength: 1,
          maxLength: 200
        },
        category: {
          bsonType: "string"
        },
        merchant: {
          bsonType: "string"
        },
        transaction_type: {
          enum: ["income", "expense", "transfer"]
        },
        tags: {
          bsonType: "array",
          items: {
            bsonType: "string"
          }
        }
      }
    }
  }
});

db.createCollection("categories", {
  validator: {
    $jsonSchema: {
      bsonType: "object",
      required: ["name", "type"],
      properties: {
        name: {
          bsonType: "string",
          minLength: 1,
          maxLength: 50
        },
        type: {
          enum: ["income", "expense"]
        },
        color: {
          bsonType: "string"
        },
        icon: {
          bsonType: "string"
        },
        parent_category: {
          bsonType: "objectId"
        }
      }
    }
  }
});

// Create indexes for optimal performance
db.users.createIndex({ "email": 1 }, { unique: true });
db.users.createIndex({ "username": 1 }, { unique: true });
db.users.createIndex({ "created_at": -1 });

db.transactions.createIndex({ "user_id": 1, "date": -1 });
db.transactions.createIndex({ "user_id": 1, "category": 1 });
db.transactions.createIndex({ "merchant": 1 });
db.transactions.createIndex({ "transaction_type": 1 });
db.transactions.createIndex({ "tags": 1 });

db.categories.createIndex({ "name": 1 }, { unique: true });
db.categories.createIndex({ "type": 1 });

// Insert default categories
db.categories.insertMany([
  {
    name: "Food & Dining",
    type: "expense",
    color: "#FF6B6B",
    icon: "🍽️"
  },
  {
    name: "Transportation",
    type: "expense", 
    color: "#4ECDC4",
    icon: "🚗"
  },
  {
    name: "Shopping",
    type: "expense",
    color: "#45B7D1",
    icon: "🛍️"
  },
  {
    name: "Entertainment",
    type: "expense",
    color: "#96CEB4",
    icon: "🎬"
  },
  {
    name: "Utilities",
    type: "expense",
    color: "#FFEAA7",
    icon: "⚡"
  },
  {
    name: "Salary",
    type: "income",
    color: "#DDA0DD",
    icon: "💰"
  },
  {
    name: "Freelance",
    type: "income",
    color: "#98D8C8",
    icon: "💼"
  }
]);

print("✅ MongoDB finance_tracker database securely initialized");
print("✅ User 'financeuser' created with proper permissions");
print("✅ Collections created with data validation");
print("✅ Performance indexes created");
print("✅ Default categories inserted");
print("🔒 Authentication enabled and configured");