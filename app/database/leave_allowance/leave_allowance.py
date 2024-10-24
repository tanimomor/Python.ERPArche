# DATABASE_URL = "postgresql+psycopg2://postgres:15975369874125D@localhost/db_leave"
#
# engine = create_engine(DATABASE_URL)
# SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
# Base = declarative_base()
#
# # Dependency to provide DB sessions to routes
# def get_db():
#     db = SessionLocal()
#     try:
#         yield db
#     finally:
#         db.close()