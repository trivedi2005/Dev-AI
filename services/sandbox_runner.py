import os
import json
import shutil
import docker

def get_docker_client():
    """Helper to safely initialize the Docker client only when needed."""
    try:
        return docker.from_env()
    except Exception as e:
        raise RuntimeError(
            f"Could not connect to Docker. Ensure Docker Desktop is running. Details: {e}"
        )

def deploy_to_sandbox(file_path: str, container_name: str) -> int:
    client = get_docker_client()
    
    build_dir = "sandbox_build"
    os.makedirs(build_dir, exist_ok=True)
    
    # Read generated code
    with open(file_path, "r", encoding="utf-8") as f:
        code_content = f.read()
        
    # Write into build directory as 'generated_app.py'
    temp_file_path = os.path.join(build_dir, "generated_app.py")
    with open(temp_file_path, "w", encoding="utf-8") as f:
        f.write(code_content)
        
    # Copy Dockerfile template
    template_src = "Dockerfile.template"
    dockerfile_dest = os.path.join(build_dir, "Dockerfile")
    
    if not os.path.exists(template_src):
        raise FileNotFoundError("Root 'Dockerfile.template' is missing!")
        
    shutil.copy(template_src, dockerfile_dest)
    
    # Build container image
    image, _ = client.images.build(
        path=build_dir, 
        tag=f"app-{container_name.lower()}:latest", 
        rm=True
    )
    
    # Run container with resource limits on an ephemeral host port
    container = client.containers.run(
        image.id,
        detach=True,
        ports={'8000/tcp': None},
        name=f"sandbox-{container_name.lower()}",
        mem_limit="256m",
        cpu_quota=50000
    )
    
    container.reload()
    port_bindings = container.attrs['NetworkSettings']['Ports']
    host_port = port_bindings['8000/tcp'][0]['HostPort']
    
    return int(host_port)