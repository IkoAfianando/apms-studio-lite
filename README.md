# APMS Studio Lite - Local Simulator

A comprehensive local development environment for simulating the APMS (Advanced Process Monitoring System) data flow: MQTT → EMQX → Ingestor → Postgres → Grafana.

## 🚀 Quick Start (5 minutes)

```bash
# 1. Clone and setup
git clone https://github.com/IkoAfianando/apms-studio-lite
cd apms-studio-lite

# 2. Configure environment
cp .env.example .env

# 3. Start all services
docker compose up --build -d

# 4. Wait for services to be ready (2-3 minutes)
docker compose ps

# 5. Generate sample data
./quick_data.sh 100

# 6. Open dashboard
open http://localhost:3300  # admin/admin
```

**That's it!** Your APMS dashboard will be running with real-time data.

## 📋 Documentation

- **[Quick Start Guide](docs/quick-start.md)** - Get up and running in 5 minutes
- **[Complete Setup Guide](docs/setup-guide.md)** - Detailed installation instructions
- **[Prerequisites](docs/prerequisites.md)** - System requirements and dependencies
- **[Environment Configuration](docs/environment-config.md)** - Configure for different environments
- **[Data Generation](docs/data-generation.md)** - Generate test data and performance testing
- **[Database Seeding](docs/database-seeding.md)** - Populate database with initial data
- **[Services Overview](docs/services-overview.md)** - Detailed service architecture
- **[Troubleshooting](docs/troubleshooting.md)** - Common issues and solutions
- **[Development](docs/development.md)** - Local development setup and contribution guidelines
- **[API Reference](docs/api-reference.md)** - Complete REST API documentation
- **[Enhanced SOP](docs/enhanced-sop.md)** - Comprehensive standard operating procedures

## 🎯 What You Can Achieve

### Complete IoT Data Pipeline
- **MQTT Message Ingestion**: Real-time data collection from edge devices
- **Data Processing**: Automatic validation and transformation
- **Database Storage**: Structured data persistence with constraints
- **Visualization**: Professional dashboards with real-time updates

### Manufacturing Analytics
- **Production Monitoring**: Track cycle times, efficiency, and quality
- **Equipment Health**: Monitor CPU, memory, and system performance
- **Quality Control**: Defect rates and inspection results
- **Multi-Site Support**: Centralized view across multiple facilities

### Development & Testing
- **Safe Environment**: Test without affecting production systems
- **Rapid Iteration**: Quick deployment and modification
- **Scalability Testing**: Simulate multiple devices and high data volumes
- **Integration Testing**: Validate complete system workflows

## 🏗️ Architecture

```
[MQTT Publisher] → [EMQX Broker] → [Ingestor Service] → [Postgres DB] → [Grafana Dashboard]
     ↑                    ↑                ↑                     ↑              ↑
   Test Data         Message Broker    Data Processing     Data Storage   Visualization
```

## 📊 Key Features

- ✅ **Complete Data Pipeline**: MQTT → Database → Visualization
- ✅ **Real-time Monitoring**: Live dashboards with auto-refresh
- ✅ **Multi-site Support**: Simulate multiple plants and edge devices
- ✅ **Rich Data Types**: System metrics, production data, alerts, and more
- ✅ **Easy Setup**: Docker-based with one-command deployment
- ✅ **Extensible**: Add custom metrics and dashboards easily
- ✅ **Performance Testing**: Built-in load testing and monitoring tools
- ✅ **Professional Documentation**: Comprehensive guides and troubleshooting

## 🔧 Services Included

| Service | URL | Purpose | Credentials |
|---------|-----|---------|-------------|
| **Grafana** | http://localhost:3300 | Main dashboard | admin/admin |
| **EMQX** | http://localhost:18085 | MQTT monitoring | admin/public |
| **API** | http://localhost:8000 | REST API | - |
| **PostgreSQL** | localhost:5432 | Database | apms/pgpass |

## 📈 Data Generation Options

Choose the right data generator for your needs:

- **`./quick_data.sh 100`** - Fast data generation for basic testing
- **`python tools/data_generator.py`** - Complete metrics for dashboard testing
- **`python tools/enhanced_data_generator.py`** - Realistic patterns with AI data
- **`./performance_test.sh`** - Load testing with 1000 messages
- **`./load_test.sh`** - Concurrent publishers for stress testing

## 🚀 Quick Commands

```bash
# Start all services
docker compose up --build -d

# Check status
docker compose ps

# Generate data
./quick_data.sh 100

# Monitor services
./monitor.sh

# View logs
docker compose logs -f

# Stop all services
docker compose down
```

## 📞 Support & Resources

### Getting Help
1. **Check Documentation**: Start with the [Quick Start Guide](docs/quick-start.md)
2. **Review Logs**: `docker compose logs` often shows the problem
3. **Troubleshooting Guide**: See [common issues](docs/troubleshooting.md)
4. **GitHub Issues**: Search for similar problems or create new issues

### Community
- **GitHub Repository**: https://github.com/IkoAfianando/apms-studio-lite
- **Issues**: Report bugs and request features
- **Discussions**: Share experiences and ask questions

### Useful Links
- [Prerequisites](docs/prerequisites.md) - System requirements
- [Development](docs/development.md) - Contributing guidelines
- [API Reference](docs/api-reference.md) - REST API documentation
- [Enhanced SOP](docs/enhanced-sop.md) - Comprehensive procedures

---

**🎉 Ready for your APMS simulation!**

This simulator provides everything you need to test, develop, and demonstrate the complete APMS data pipeline. Whether you're a developer building new features, a tester validating functionality, or a stakeholder evaluating the system, APMS Studio Lite gives you a production-ready environment without the complexity of factory deployment.

**Happy simulating! 🚀**
