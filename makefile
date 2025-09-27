#-----------
# Dashboard
#-----------
app:
	@curl -LsSf https://astral.sh/uv/install.sh | sh
	@uv install -r requirements.txt
	@python -m src.run

dashboard:
	@python -m src.run

#-----------------
# Data pipeline
#-----------------
data:
	@python -m scripts.validate_species_expansion

#------------------
# Cleaning folders
#------------------
## Delete all compiled Python files
clean:
	@echo "Cleaning compiled Python files..."
	@find . -type f -name "*.py[co]" -delete
	@find . -type d -name "__pycache__" -delete
