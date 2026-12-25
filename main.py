from fastapi import FastAPI  # pyright: ignore[reportMissingImports]

app = FastAPI() # Create a FastAPI Instance

@app.get("/")  # Create a GET endpoint at the root URL
def read_root():
    return {"Hello": "World"}  # Return a JSON response with a greeting message

@app.get("/health")
def health_check():
    return {"status":200, "message": "OK"}  # Return a JSON response indicating the health status of the application