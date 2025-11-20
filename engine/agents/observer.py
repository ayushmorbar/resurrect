import docker
import os

class Observer:
    """
    Observer agent responsible for running tests and capturing logs.
    """
    def __init__(self):
        self.client = docker.from_env()
        self.image_tag = "resurrect-box"

    def build_image(self):
        """
        Builds the Docker image for the sandbox environment.
        """
        try:
            print(f"Building image {self.image_tag}...")
            self.client.images.build(path=".", dockerfile="Dockerfile.sandbox", tag=self.image_tag)
            print(f"Image {self.image_tag} built successfully.")
            return True
        except docker.errors.BuildError as e:
            print(f"Build failed: {e}")
            return False

    def run_test(self, repo_path: str, test_command: str = None):
        """
        Runs tests in the given container and returns the result.

        Args:
            repo_path (str): The path to the user's code.
            test_command (str): The command to run tests. If None, auto-detected.

        Returns:
            tuple: (success (bool), logs (str))
        """
        # Auto-detect package manager and construct command
        is_pnpm = os.path.exists(os.path.join(repo_path, "pnpm-lock.yaml"))
        pkg_manager = "pnpm" if is_pnpm else "npm"
        
        if test_command is None:
            test_command = f"{pkg_manager} test"

        # Check for node_modules
        node_modules_path = os.path.join(repo_path, "node_modules")
        needs_install = not os.path.exists(node_modules_path)
        
        full_command = test_command
        if needs_install:
            install_cmd = f"{pkg_manager} install"
            full_command = f"{install_cmd} && {test_command}"
            print(f"Dependencies missing. Running: {full_command}")
        else:
            print(f"Running: {full_command}")

        container = None
        try:
            # Run the container
            # Use /bin/sh -c to handle && operator
            container = self.client.containers.run(
                self.image_tag,
                command=f'/bin/sh -c "{full_command}"',
                volumes={os.path.abspath(repo_path): {'bind': '/app', 'mode': 'rw'}},
                working_dir="/app",
                detach=True,
                stderr=True,
                stdout=True
            )

            # Wait for the container to finish
            result = container.wait()
            exit_code = result['StatusCode']
            
            # Capture logs
            logs = container.logs(stdout=True, stderr=True).decode('utf-8')

            if exit_code == 0:
                return True, "Tests Passed"
            else:
                return False, logs

        except Exception as e:
            return False, f"Execution failed: {e}"
        finally:
            # Cleanup
            if container:
                try:
                    container.remove(force=True)
                except:
                    pass
