# AWS Deployment Guide

This guide will help you deploy the Destiny 2 Player Dashboard to AWS.

## Prerequisites

- AWS Account
- Docker installed locally (for testing)
- Bungie API Key in `.env` file
- GitHub repository set up

## Option 1: AWS Lightsail (Recommended - Easiest)

**Cost:** ~$5/month | **Setup Time:** 15 minutes

### Steps:

1. **Create Lightsail Container Service**
   ```bash
   # Install AWS CLI if not already installed
   brew install awscli

   # Configure AWS credentials
   aws configure
   ```

2. **Create container service**
   ```bash
   aws lightsail create-container-service \
     --service-name destiny-dashboard \
     --power small \
     --scale 1
   ```

3. **Build and push Docker image**
   ```bash
   # Build locally
   docker build -t destiny-dashboard .

   # Push to Lightsail
   aws lightsail push-container-image \
     --service-name destiny-dashboard \
     --label destiny-dashboard \
     --image destiny-dashboard:latest
   ```

4. **Create deployment JSON**

   Create `lightsail-deployment.json`:
   ```json
   {
     "containers": {
       "destiny-dashboard": {
         "image": ":destiny-dashboard.destiny-dashboard.1",
         "environment": {
           "BUNGIE_API_KEY": "your_api_key_here"
         },
         "ports": {
           "8501": "HTTP"
         }
       }
     },
     "publicEndpoint": {
       "containerName": "destiny-dashboard",
       "containerPort": 8501,
       "healthCheck": {
         "path": "/_stcore/health"
       }
     }
   }
   ```

5. **Deploy**
   ```bash
   aws lightsail create-container-service-deployment \
     --service-name destiny-dashboard \
     --cli-input-json file://lightsail-deployment.json
   ```

6. **Get your URL**
   ```bash
   aws lightsail get-container-services --service-name destiny-dashboard
   ```

---

## Option 2: AWS EC2 (Free Tier Available)

**Cost:** Free for 12 months (t2.micro) | **Setup Time:** 30 minutes

### Steps:

1. **Launch EC2 Instance**
   - Go to AWS Console → EC2
   - Click "Launch Instance"
   - Choose: Ubuntu Server 22.04 LTS
   - Instance type: t2.micro (free tier)
   - Configure Security Group:
     - SSH (22) - Your IP
     - HTTP (80) - Anywhere
     - Custom TCP (8501) - Anywhere
   - Create/select key pair
   - Launch

2. **Connect to instance**
   ```bash
   ssh -i your-key.pem ubuntu@your-ec2-ip
   ```

3. **Install Docker**
   ```bash
   sudo apt update
   sudo apt install -y docker.io docker-compose
   sudo usermod -aG docker ubuntu
   exit  # Log out and back in
   ```

4. **Clone repository**
   ```bash
   git clone https://github.com/lonnfors/bungie-destiny-API-test.git
   cd bungie-destiny-API-test
   ```

5. **Set up environment**
   ```bash
   nano .env
   # Add: BUNGIE_API_KEY=your_key_here
   ```

6. **Build and run**
   ```bash
   docker-compose up -d
   ```

7. **Access your app**
   - Open: `http://your-ec2-ip:8501`

### Optional: Set up domain and SSL

```bash
# Install nginx
sudo apt install -y nginx certbot python3-certbot-nginx

# Configure nginx reverse proxy
sudo nano /etc/nginx/sites-available/destiny-dashboard

# Add:
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://localhost:8501;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
    }
}

# Enable site
sudo ln -s /etc/nginx/sites-available/destiny-dashboard /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx

# Get SSL certificate
sudo certbot --nginx -d your-domain.com
```

---

## Option 3: AWS App Runner (Modern & Automated)

**Cost:** Pay-per-use (~$10-20/month) | **Setup Time:** 10 minutes

### Steps:

1. **Go to AWS Console → App Runner**

2. **Create service**
   - Source: GitHub
   - Connect your repository
   - Branch: main
   - Build settings:
     - Runtime: Python 3
     - Build command: `pip install -r requirements.txt`
     - Start command: `streamlit run destiny_dashboard.py --server.port=8501 --server.address=0.0.0.0`
   - Port: 8501

3. **Add environment variables**
   - Add `BUNGIE_API_KEY` with your API key

4. **Deploy**
   - App Runner will auto-deploy on every push to GitHub

---

## Option 4: AWS ECS with Fargate (Production-Ready)

**Cost:** ~$15-30/month | **Setup Time:** 45 minutes

### Steps:

1. **Create ECR Repository**
   ```bash
   aws ecr create-repository --repository-name destiny-dashboard
   ```

2. **Build and push to ECR**
   ```bash
   # Login to ECR
   aws ecr get-login-password --region us-east-1 | \
     docker login --username AWS --password-stdin \
     <your-account-id>.dkr.ecr.us-east-1.amazonaws.com

   # Build
   docker build -t destiny-dashboard .

   # Tag
   docker tag destiny-dashboard:latest \
     <your-account-id>.dkr.ecr.us-east-1.amazonaws.com/destiny-dashboard:latest

   # Push
   docker push <your-account-id>.dkr.ecr.us-east-1.amazonaws.com/destiny-dashboard:latest
   ```

3. **Create ECS Cluster**
   - Go to ECS Console
   - Create cluster (Networking only - Fargate)

4. **Create Task Definition**
   - Use image from ECR
   - Container port: 8501
   - Add environment variable: BUNGIE_API_KEY
   - Task memory: 1GB
   - Task CPU: 0.5 vCPU

5. **Create Service**
   - Launch type: Fargate
   - Desired tasks: 1
   - Load balancer: Application Load Balancer (optional)

6. **Configure security group**
   - Allow inbound on port 8501

---

## Testing Locally First

Before deploying, test locally:

```bash
# Create .env file
cp .env.example .env
# Add your API key

# Build Docker image
docker build -t destiny-dashboard .

# Run container
docker run -p 8501:8501 --env-file .env destiny-dashboard

# Or use docker-compose
docker-compose up
```

Visit: http://localhost:8501

---

## Environment Variables

Required:
- `BUNGIE_API_KEY` - Your Bungie API key

---

## Monitoring & Logs

### Lightsail
```bash
aws lightsail get-container-log --service-name destiny-dashboard
```

### EC2
```bash
docker logs -f destiny-dashboard
```

### ECS
Check CloudWatch Logs in AWS Console

---

## Troubleshooting

**Port already in use:**
```bash
docker stop $(docker ps -q)
```

**Build fails:**
```bash
docker build --no-cache -t destiny-dashboard .
```

**Container won't start:**
```bash
docker logs <container-id>
```

---

## Cost Comparison

| Service | Monthly Cost | Best For |
|---------|-------------|----------|
| Lightsail | $5-10 | Simple deployment |
| EC2 t2.micro | Free (12mo) then $8 | Learning, control |
| App Runner | $10-20 | Auto-scaling |
| ECS Fargate | $15-30 | Production apps |

---

## My Recommendation

**Start with AWS Lightsail** - it's the easiest and most cost-effective for this project. You can always migrate to a more complex solution later if needed.

---

## Support

For issues, check:
- [AWS Lightsail Docs](https://docs.aws.amazon.com/lightsail/)
- [Docker Docs](https://docs.docker.com/)
- [Streamlit Deployment](https://docs.streamlit.io/streamlit-community-cloud/get-started/deploy-an-app)
