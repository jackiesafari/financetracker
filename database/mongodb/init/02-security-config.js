// MongoDB Security Configuration Script
// Additional security settings for production readiness

// Switch to admin database for security configuration
db = db.getSiblingDB('admin');

// Enable audit logging for security monitoring
db.runCommand({
  setParameter: 1,
  auditAuthorizationSuccess: true
});

// Create a read-only user for analytics (if needed)
db.createUser({
  user: "finance_analytics",
  pwd: "analytics_pass_2024",
  roles: [
    {
      role: "read",
      db: "finance_tracker"
    }
  ]
});

// Switch back to finance_tracker database
db = db.getSiblingDB('finance_tracker');

// Create additional security indexes
db.users.createIndex({ "last_login": -1 });
db.users.createIndex({ "failed_login_attempts": 1 });

// Create audit collection for security events
db.createCollection("audit_logs", {
  validator: {
    $jsonSchema: {
      bsonType: "object",
      required: ["user_id", "action", "timestamp"],
      properties: {
        user_id: {
          bsonType: "objectId"
        },
        action: {
          enum: ["login", "logout", "create", "update", "delete", "export"]
        },
        timestamp: {
          bsonType: "date"
        },
        ip_address: {
          bsonType: "string"
        },
        user_agent: {
          bsonType: "string"
        },
        details: {
          bsonType: "object"
        }
      }
    }
  }
});

db.audit_logs.createIndex({ "user_id": 1, "timestamp": -1 });
db.audit_logs.createIndex({ "action": 1, "timestamp": -1 });

print("🔒 Additional security configurations applied");
print("📊 Analytics user created for read-only access");
print("📝 Audit logging enabled");
print("🔍 Security indexes created");
