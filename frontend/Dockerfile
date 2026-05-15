# Use an official Nginx runtime as a parent image
FROM nginx:alpine

# Copy our custom index.html into the Nginx default directory
COPY index.html /usr/share/nginx/html/index.html

# Expose port 80 (standard HTTP port)
EXPOSE 80

# Nginx runs by default, so we don't need a CMD
