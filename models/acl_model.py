from sqlalchemy import Column, Integer, String, DateTime, JSON
from sqlalchemy.dialects.mysql import LONGTEXT
from database.db import Base
from datetime import datetime

class ACL(Base):
    __tablename__ = "ACL"
    
    id = Column(Integer, primary_key=True, unique=True, nullable=False)
    key = Column(String, unique=True, nullable=False)
    api_key = Column(String, nullable=True)  # For authentication
    createdAt = Column(DateTime, nullable=False, default=datetime.utcnow)
    updatedAt = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
    permissions = Column(JSON, nullable=False)

# Example of permissions structure:
            # /**
            #    {
            #      "api":{
            #        "global":true,
            #          "paths":{
            #            "acl":{
            #              "perms":{
            #                "can_add":true
            #              }
            #            },
            #            "appeals":{
            #              "perms":{
            #                "can_add":true
            #              }
            #            },
            #            "bans":{
            #             "perms":{
            #               "can_add_3rd_party":true
            #             }
            #           },
            #           "bc":{
            #             "perms":{
            #               "can_add":true
            #             }
            #           },
            #           "cache":{
            #             "perms":{
            #               "can_add_standalone":true
            #             }
            #           }
            #         }
            #       },
            #       "dashboard":true
            #     }
            # 
            # 
            # 