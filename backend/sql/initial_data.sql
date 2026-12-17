-- TaskFlow bootstrap for MySQL 8.4, generated from a newly migrated database.
-- Use only with a new, empty database. Example database creation, if needed:
-- CREATE DATABASE taskflow CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;
-- Select your database when running this file: mysql -u USER -p taskflow < initial_data.sql
-- Includes tables, indexes, Django migration records, permissions and system defaults.
-- Contains no user accounts, organizations, projects, or demo data.
-- For an existing schema or later upgrades, use Django migrate.


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `accounts_auditevent` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `action` varchar(32) NOT NULL,
  `entity_type` varchar(80) NOT NULL,
  `entity_id` varchar(80) NOT NULL,
  `summary` varchar(255) NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `actor_id` bigint DEFAULT NULL,
  `organization_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  KEY `accounts_auditevent_actor_id_179eee89_fk_accounts_user_id` (`actor_id`),
  KEY `audit_org_created_idx` (`organization_id`,`created_at` DESC),
  CONSTRAINT `accounts_auditevent_actor_id_179eee89_fk_accounts_user_id` FOREIGN KEY (`actor_id`) REFERENCES `accounts_user` (`id`),
  CONSTRAINT `accounts_auditevent_organization_id_5fa8aa26_fk_accounts_` FOREIGN KEY (`organization_id`) REFERENCES `accounts_organization` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `accounts_navigationpreference` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `items` json NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `organization_id` bigint NOT NULL,
  `user_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `unique_navigation_per_user_organization` (`user_id`,`organization_id`),
  KEY `accounts_navigationp_organization_id_3f7f665a_fk_accounts_` (`organization_id`),
  CONSTRAINT `accounts_navigationp_organization_id_3f7f665a_fk_accounts_` FOREIGN KEY (`organization_id`) REFERENCES `accounts_organization` (`id`),
  CONSTRAINT `accounts_navigationp_user_id_f6f09be6_fk_accounts_` FOREIGN KEY (`user_id`) REFERENCES `accounts_user` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `accounts_organization` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `name` varchar(100) NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `owner_id` bigint DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `accounts_organization_owner_id_55bbcc9e_fk_accounts_user_id` (`owner_id`),
  CONSTRAINT `accounts_organization_owner_id_55bbcc9e_fk_accounts_user_id` FOREIGN KEY (`owner_id`) REFERENCES `accounts_user` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `accounts_organizationmembership` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `role` varchar(12) NOT NULL,
  `default_project_id` bigint DEFAULT NULL,
  `organization_id` bigint NOT NULL,
  `user_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `unique_organization_member` (`organization_id`,`user_id`),
  KEY `accounts_organizatio_default_project_id_4bfe9c38_fk_projects_` (`default_project_id`),
  KEY `accounts_organizatio_user_id_8cbb5f64_fk_accounts_` (`user_id`),
  CONSTRAINT `accounts_organizatio_default_project_id_4bfe9c38_fk_projects_` FOREIGN KEY (`default_project_id`) REFERENCES `projects_project` (`id`),
  CONSTRAINT `accounts_organizatio_organization_id_c57f0637_fk_accounts_` FOREIGN KEY (`organization_id`) REFERENCES `accounts_organization` (`id`),
  CONSTRAINT `accounts_organizatio_user_id_8cbb5f64_fk_accounts_` FOREIGN KEY (`user_id`) REFERENCES `accounts_user` (`id`),
  CONSTRAINT `valid_organization_role` CHECK ((`role` in (_utf8mb4'admin',_utf8mb4'member')))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `accounts_typographypreference` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `font_family` varchar(100) NOT NULL,
  `font_size` smallint unsigned NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `organization_id` bigint NOT NULL,
  `user_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `unique_typography_per_user_organization` (`user_id`,`organization_id`),
  KEY `accounts_typographyp_organization_id_c5766a63_fk_accounts_` (`organization_id`),
  CONSTRAINT `accounts_typographyp_organization_id_c5766a63_fk_accounts_` FOREIGN KEY (`organization_id`) REFERENCES `accounts_organization` (`id`),
  CONSTRAINT `accounts_typographyp_user_id_2fbf8753_fk_accounts_` FOREIGN KEY (`user_id`) REFERENCES `accounts_user` (`id`),
  CONSTRAINT `accounts_typographypreference_chk_1` CHECK ((`font_size` >= 0)),
  CONSTRAINT `valid_typography_size` CHECK (((`font_size` >= 12) and (`font_size` <= 24)))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `accounts_user` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `password` varchar(128) NOT NULL,
  `last_login` datetime(6) DEFAULT NULL,
  `is_superuser` tinyint(1) NOT NULL,
  `first_name` varchar(150) NOT NULL,
  `last_name` varchar(150) NOT NULL,
  `is_active` tinyint(1) NOT NULL,
  `date_joined` datetime(6) NOT NULL,
  `email` varchar(254) NOT NULL,
  `role_id` bigint DEFAULT NULL,
  `department` varchar(100) NOT NULL,
  `job_title` varchar(100) NOT NULL,
  `profile_photo` varchar(100) DEFAULT NULL,
  `default_project_id` bigint DEFAULT NULL,
  `about_me` longtext NOT NULL,
  `account_type` varchar(20) NOT NULL,
  `active_organization_id` bigint DEFAULT NULL,
  `organization_limit` smallint unsigned NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `email` (`email`),
  UNIQUE KEY `unique_user_email_casefold` ((lower(`email`))),
  KEY `accounts_user_role_id_a6dd19b0_fk_projects_projectrole_id` (`role_id`),
  KEY `accounts_user_default_project_id_29956eeb_fk_projects_project_id` (`default_project_id`),
  KEY `accounts_user_active_organization__2296180a_fk_accounts_` (`active_organization_id`),
  CONSTRAINT `accounts_user_active_organization__2296180a_fk_accounts_` FOREIGN KEY (`active_organization_id`) REFERENCES `accounts_organization` (`id`),
  CONSTRAINT `accounts_user_default_project_id_29956eeb_fk_projects_project_id` FOREIGN KEY (`default_project_id`) REFERENCES `projects_project` (`id`),
  CONSTRAINT `accounts_user_role_id_a6dd19b0_fk_projects_projectrole_id` FOREIGN KEY (`role_id`) REFERENCES `projects_projectrole` (`id`),
  CONSTRAINT `accounts_user_chk_1` CHECK ((`organization_limit` >= 0))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `accounts_user_groups` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `user_id` bigint NOT NULL,
  `group_id` int NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `accounts_user_groups_user_id_group_id_59c0b32f_uniq` (`user_id`,`group_id`),
  KEY `accounts_user_groups_group_id_bd11a704_fk_auth_group_id` (`group_id`),
  CONSTRAINT `accounts_user_groups_group_id_bd11a704_fk_auth_group_id` FOREIGN KEY (`group_id`) REFERENCES `auth_group` (`id`),
  CONSTRAINT `accounts_user_groups_user_id_52b62117_fk_accounts_user_id` FOREIGN KEY (`user_id`) REFERENCES `accounts_user` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `accounts_user_user_permissions` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `user_id` bigint NOT NULL,
  `permission_id` int NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `accounts_user_user_permi_user_id_permission_id_2ab516c2_uniq` (`user_id`,`permission_id`),
  KEY `accounts_user_user_p_permission_id_113bb443_fk_auth_perm` (`permission_id`),
  CONSTRAINT `accounts_user_user_p_permission_id_113bb443_fk_auth_perm` FOREIGN KEY (`permission_id`) REFERENCES `auth_permission` (`id`),
  CONSTRAINT `accounts_user_user_p_user_id_e4f0a161_fk_accounts_` FOREIGN KEY (`user_id`) REFERENCES `accounts_user` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `auth_group` (
  `id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(150) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `name` (`name`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `auth_group_permissions` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `group_id` int NOT NULL,
  `permission_id` int NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `auth_group_permissions_group_id_permission_id_0cd325b0_uniq` (`group_id`,`permission_id`),
  KEY `auth_group_permissio_permission_id_84c5c92e_fk_auth_perm` (`permission_id`),
  CONSTRAINT `auth_group_permissio_permission_id_84c5c92e_fk_auth_perm` FOREIGN KEY (`permission_id`) REFERENCES `auth_permission` (`id`),
  CONSTRAINT `auth_group_permissions_group_id_b120cbf9_fk_auth_group_id` FOREIGN KEY (`group_id`) REFERENCES `auth_group` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `auth_permission` (
  `id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(255) NOT NULL,
  `content_type_id` int NOT NULL,
  `codename` varchar(100) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `auth_permission_content_type_id_codename_01ab375a_uniq` (`content_type_id`,`codename`),
  CONSTRAINT `auth_permission_content_type_id_2f476e4b_fk_django_co` FOREIGN KEY (`content_type_id`) REFERENCES `django_content_type` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=133 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

INSERT INTO `auth_permission` VALUES (1,'Can add log entry',1,'add_logentry'),(2,'Can change log entry',1,'change_logentry'),(3,'Can delete log entry',1,'delete_logentry'),(4,'Can view log entry',1,'view_logentry'),(5,'Can add permission',3,'add_permission'),(6,'Can change permission',3,'change_permission'),(7,'Can delete permission',3,'delete_permission'),(8,'Can view permission',3,'view_permission'),(9,'Can add group',2,'add_group'),(10,'Can change group',2,'change_group'),(11,'Can delete group',2,'delete_group'),(12,'Can view group',2,'view_group'),(13,'Can add content type',4,'add_contenttype'),(14,'Can change content type',4,'change_contenttype'),(15,'Can delete content type',4,'delete_contenttype'),(16,'Can view content type',4,'view_contenttype'),(17,'Can add session',5,'add_session'),(18,'Can change session',5,'change_session'),(19,'Can delete session',5,'delete_session'),(20,'Can view session',5,'view_session'),(21,'Can add user',11,'add_user'),(22,'Can change user',11,'change_user'),(23,'Can delete user',11,'delete_user'),(24,'Can view user',11,'view_user'),(25,'Can add organization',8,'add_organization'),(26,'Can change organization',8,'change_organization'),(27,'Can delete organization',8,'delete_organization'),(28,'Can view organization',8,'view_organization'),(29,'Can add navigation preference',7,'add_navigationpreference'),(30,'Can change navigation preference',7,'change_navigationpreference'),(31,'Can delete navigation preference',7,'delete_navigationpreference'),(32,'Can view navigation preference',7,'view_navigationpreference'),(33,'Can add typography preference',10,'add_typographypreference'),(34,'Can change typography preference',10,'change_typographypreference'),(35,'Can delete typography preference',10,'delete_typographypreference'),(36,'Can view typography preference',10,'view_typographypreference'),(37,'Can add audit event',6,'add_auditevent'),(38,'Can change audit event',6,'change_auditevent'),(39,'Can delete audit event',6,'delete_auditevent'),(40,'Can view audit event',6,'view_auditevent'),(41,'Can add organization membership',9,'add_organizationmembership'),(42,'Can change organization membership',9,'change_organizationmembership'),(43,'Can delete organization membership',9,'delete_organizationmembership'),(44,'Can view organization membership',9,'view_organizationmembership'),(45,'Can add project',13,'add_project'),(46,'Can change project',13,'change_project'),(47,'Can delete project',13,'delete_project'),(48,'Can view project',13,'view_project'),(49,'Can add project role',16,'add_projectrole'),(50,'Can change project role',16,'change_projectrole'),(51,'Can delete project role',16,'delete_projectrole'),(52,'Can view project role',16,'view_projectrole'),(53,'Can add project membership',15,'add_projectmembership'),(54,'Can change project membership',15,'change_projectmembership'),(55,'Can delete project membership',15,'delete_projectmembership'),(56,'Can view project membership',15,'view_projectmembership'),(57,'Can add planning item',12,'add_planningitem'),(58,'Can change planning item',12,'change_planningitem'),(59,'Can delete planning item',12,'delete_planningitem'),(60,'Can view planning item',12,'view_planningitem'),(61,'Can add release approval',18,'add_releaseapproval'),(62,'Can change release approval',18,'change_releaseapproval'),(63,'Can delete release approval',18,'delete_releaseapproval'),(64,'Can view release approval',18,'view_releaseapproval'),(65,'Can add project access request',14,'add_projectaccessrequest'),(66,'Can change project access request',14,'change_projectaccessrequest'),(67,'Can delete project access request',14,'delete_projectaccessrequest'),(68,'Can view project access request',14,'view_projectaccessrequest'),(69,'Can add project workflow graph',17,'add_projectworkflowgraph'),(70,'Can change project workflow graph',17,'change_projectworkflowgraph'),(71,'Can delete project workflow graph',17,'delete_projectworkflowgraph'),(72,'Can view project workflow graph',17,'view_projectworkflowgraph'),(73,'Can add task',27,'add_task'),(74,'Can change task',27,'change_task'),(75,'Can delete task',27,'delete_task'),(76,'Can view task',27,'view_task'),(77,'Can add sprint',25,'add_sprint'),(78,'Can change sprint',25,'change_sprint'),(79,'Can delete sprint',25,'delete_sprint'),(80,'Can view sprint',25,'view_sprint'),(81,'Can add board column',20,'add_boardcolumn'),(82,'Can change board column',20,'change_boardcolumn'),(83,'Can delete board column',20,'delete_boardcolumn'),(84,'Can view board column',20,'view_boardcolumn'),(85,'Can add workflow status',30,'add_workflowstatus'),(86,'Can change workflow status',30,'change_workflowstatus'),(87,'Can delete workflow status',30,'delete_workflowstatus'),(88,'Can view workflow status',30,'view_workflowstatus'),(89,'Can add task comment',28,'add_taskcomment'),(90,'Can change task comment',28,'change_taskcomment'),(91,'Can delete task comment',28,'delete_taskcomment'),(92,'Can view task comment',28,'view_taskcomment'),(93,'Can add task history',29,'add_taskhistory'),(94,'Can change task history',29,'change_taskhistory'),(95,'Can delete task history',29,'delete_taskhistory'),(96,'Can view task history',29,'view_taskhistory'),(97,'Can add agile board',19,'add_agileboard'),(98,'Can change agile board',19,'change_agileboard'),(99,'Can delete agile board',19,'delete_agileboard'),(100,'Can view agile board',19,'view_agileboard'),(101,'Can add board column status',21,'add_boardcolumnstatus'),(102,'Can change board column status',21,'change_boardcolumnstatus'),(103,'Can delete board column status',21,'delete_boardcolumnstatus'),(104,'Can view board column status',21,'view_boardcolumnstatus'),(105,'Can add estimation import',22,'add_estimationimport'),(106,'Can change estimation import',22,'change_estimationimport'),(107,'Can delete estimation import',22,'delete_estimationimport'),(108,'Can view estimation import',22,'view_estimationimport'),(109,'Can add project absence',23,'add_projectabsence'),(110,'Can change project absence',23,'change_projectabsence'),(111,'Can delete project absence',23,'delete_projectabsence'),(112,'Can view project absence',23,'view_projectabsence'),(113,'Can add project holiday',24,'add_projectholiday'),(114,'Can change project holiday',24,'change_projectholiday'),(115,'Can delete project holiday',24,'delete_projectholiday'),(116,'Can view project holiday',24,'view_projectholiday'),(117,'Can add sprint member capacity',26,'add_sprintmembercapacity'),(118,'Can change sprint member capacity',26,'change_sprintmembercapacity'),(119,'Can delete sprint member capacity',26,'delete_sprintmembercapacity'),(120,'Can view sprint member capacity',26,'view_sprintmembercapacity'),(121,'Can add folder',32,'add_folder'),(122,'Can change folder',32,'change_folder'),(123,'Can delete folder',32,'delete_folder'),(124,'Can view folder',32,'view_folder'),(125,'Can add document',31,'add_document'),(126,'Can change document',31,'change_document'),(127,'Can delete document',31,'delete_document'),(128,'Can view document',31,'view_document'),(129,'Can add resource link',33,'add_resourcelink'),(130,'Can change resource link',33,'change_resourcelink'),(131,'Can delete resource link',33,'delete_resourcelink'),(132,'Can view resource link',33,'view_resourcelink');
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `django_admin_log` (
  `id` int NOT NULL AUTO_INCREMENT,
  `action_time` datetime(6) NOT NULL,
  `object_id` longtext,
  `object_repr` varchar(200) NOT NULL,
  `action_flag` smallint unsigned NOT NULL,
  `change_message` longtext NOT NULL,
  `content_type_id` int DEFAULT NULL,
  `user_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  KEY `django_admin_log_content_type_id_c4bce8eb_fk_django_co` (`content_type_id`),
  KEY `django_admin_log_user_id_c564eba6_fk_accounts_user_id` (`user_id`),
  CONSTRAINT `django_admin_log_content_type_id_c4bce8eb_fk_django_co` FOREIGN KEY (`content_type_id`) REFERENCES `django_content_type` (`id`),
  CONSTRAINT `django_admin_log_user_id_c564eba6_fk_accounts_user_id` FOREIGN KEY (`user_id`) REFERENCES `accounts_user` (`id`),
  CONSTRAINT `django_admin_log_chk_1` CHECK ((`action_flag` >= 0))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `django_content_type` (
  `id` int NOT NULL AUTO_INCREMENT,
  `app_label` varchar(100) NOT NULL,
  `model` varchar(100) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `django_content_type_app_label_model_76bd3d3b_uniq` (`app_label`,`model`)
) ENGINE=InnoDB AUTO_INCREMENT=34 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

INSERT INTO `django_content_type` VALUES (6,'accounts','auditevent'),(7,'accounts','navigationpreference'),(8,'accounts','organization'),(9,'accounts','organizationmembership'),(10,'accounts','typographypreference'),(11,'accounts','user'),(1,'admin','logentry'),(2,'auth','group'),(3,'auth','permission'),(4,'contenttypes','contenttype'),(31,'documents','document'),(32,'documents','folder'),(33,'documents','resourcelink'),(12,'projects','planningitem'),(13,'projects','project'),(14,'projects','projectaccessrequest'),(15,'projects','projectmembership'),(16,'projects','projectrole'),(17,'projects','projectworkflowgraph'),(18,'projects','releaseapproval'),(5,'sessions','session'),(19,'tasks','agileboard'),(20,'tasks','boardcolumn'),(21,'tasks','boardcolumnstatus'),(22,'tasks','estimationimport'),(23,'tasks','projectabsence'),(24,'tasks','projectholiday'),(25,'tasks','sprint'),(26,'tasks','sprintmembercapacity'),(27,'tasks','task'),(28,'tasks','taskcomment'),(29,'tasks','taskhistory'),(30,'tasks','workflowstatus');
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `django_migrations` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `app` varchar(255) NOT NULL,
  `name` varchar(255) NOT NULL,
  `applied` datetime(6) NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=78 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

INSERT INTO `django_migrations` VALUES (1,'contenttypes','0001_initial','2026-11-29 11:32:02.775047'),(2,'contenttypes','0002_remove_content_type_name','2026-11-29 11:32:02.878720'),(3,'auth','0001_initial','2026-11-29 11:32:03.185614'),(4,'auth','0002_alter_permission_name_max_length','2026-11-29 11:32:03.255025'),(5,'auth','0003_alter_user_email_max_length','2026-11-29 11:32:03.263362'),(6,'auth','0004_alter_user_username_opts','2026-11-29 11:32:03.271574'),(7,'auth','0005_alter_user_last_login_null','2026-11-29 11:32:03.279440'),(8,'auth','0006_require_contenttypes_0002','2026-11-29 11:32:03.283609'),(9,'auth','0007_alter_validators_add_error_messages','2026-11-29 11:32:03.292181'),(10,'auth','0008_alter_user_username_max_length','2026-11-29 11:32:03.299699'),(11,'auth','0009_alter_user_last_name_max_length','2026-11-29 11:32:03.307791'),(12,'auth','0010_alter_group_name_max_length','2026-11-29 11:32:03.325758'),(13,'auth','0011_update_proxy_permissions','2026-11-29 11:32:03.337190'),(14,'auth','0012_alter_user_first_name_max_length','2026-11-29 11:32:03.345273'),(15,'accounts','0001_initial','2026-11-29 11:32:03.779734'),(16,'projects','0001_initial','2026-11-29 11:32:04.195880'),(17,'projects','0002_project_description','2026-11-29 11:32:04.297560'),(18,'tasks','0001_initial','2026-11-29 11:32:04.583679'),(19,'projects','0003_project_members','2026-11-29 11:32:04.876982'),(20,'projects','0004_alter_project_members','2026-11-29 11:32:04.897318'),(21,'projects','0005_project_roles_and_memberships','2026-11-29 11:32:05.234495'),(22,'projects','0006_copy_owners_and_members','2026-11-29 11:32:05.282979'),(23,'projects','0007_remove_project_owner_and_members','2026-11-29 11:32:05.400819'),(24,'projects','0008_project_due_date','2026-11-29 11:32:05.454193'),(25,'projects','0009_rename_due_date_project_end_date_and_more','2026-11-29 11:32:05.523975'),(26,'projects','0010_projectmembership_removal_date','2026-11-29 11:32:05.590033'),(27,'tasks','0002_task_assignee_task_blocked_task_due_date_and_more','2026-11-29 11:32:06.639461'),(28,'tasks','0003_task_completed_at_task_started_at','2026-11-29 11:32:06.777370'),(29,'tasks','0004_task_blocked_by','2026-11-29 11:32:06.991033'),(30,'tasks','0005_task_parent_alter_task_work_type','2026-11-29 11:32:07.134916'),(31,'tasks','0006_sprint_is_closed','2026-11-29 11:32:07.215775'),(32,'tasks','0007_sprint_capacity_points_sprint_goal_and_more','2026-11-29 11:32:07.930665'),(33,'tasks','0008_workflow_status_and_column_groups','2026-11-29 11:32:08.082994'),(34,'tasks','0009_task_comments_and_history','2026-11-29 11:32:08.403899'),(35,'tasks','0010_agileboard','2026-11-29 11:32:08.514760'),(36,'tasks','0011_agileboard_ownership_and_sprint_board','2026-11-29 11:32:09.330717'),(37,'tasks','0012_alter_sprint_board','2026-11-29 11:32:09.472986'),(38,'tasks','0013_boardcolumnstatus_workflowstatus_project_and_more','2026-11-29 11:32:09.947220'),(39,'tasks','0014_scope_legacy_workflow_statuses','2026-11-29 11:32:09.980847'),(40,'projects','0011_project_status','2026-11-29 11:32:10.066429'),(41,'tasks','0015_remove_boardcolumn_unique_board_column_key_and_more','2026-11-29 11:32:10.244346'),(42,'tasks','0016_active_sprint_per_board','2026-11-29 11:32:10.362276'),(43,'tasks','0017_task_planned_start_date','2026-11-29 11:32:10.448787'),(44,'tasks','0018_task_roadmap_color_and_story_type','2026-11-29 11:32:10.570395'),(45,'accounts','0002_alter_user_managers','2026-11-29 11:32:10.591540'),(46,'accounts','0003_user_role','2026-11-29 11:32:10.722983'),(47,'accounts','0004_siteadmin_from_is_staff','2026-11-29 11:32:10.768118'),(48,'accounts','0005_remove_user_is_staff','2026-11-29 11:32:10.856005'),(49,'accounts','0006_user_profile_fields','2026-11-29 11:32:11.148824'),(50,'accounts','0007_user_default_project','2026-11-29 11:32:11.265757'),(51,'accounts','0008_user_about_me_alter_user_job_title','2026-11-29 11:32:11.368148'),(52,'accounts','0009_user_account_type','2026-11-29 11:32:11.477309'),(53,'accounts','0010_organization','2026-11-29 11:32:11.858853'),(54,'projects','0012_project_organization','2026-11-29 11:32:12.163207'),(55,'projects','0013_refresh_seed_project_descriptions','2026-11-29 11:32:12.189717'),(56,'accounts','0011_navigation_preferences','2026-11-29 11:32:12.364878'),(57,'accounts','0012_typography_preferences','2026-11-29 11:32:12.705125'),(58,'accounts','0013_organization_membership_and_audit','2026-11-29 11:32:13.893426'),(59,'projects','0014_planning_links_and_integrity','2026-11-29 11:32:14.297683'),(60,'accounts','0014_case_insensitive_identity','2026-11-29 11:32:14.456251'),(61,'accounts','0015_user_organization_limit','2026-11-29 11:32:14.618608'),(62,'admin','0001_initial','2026-11-29 11:32:14.807474'),(63,'admin','0002_logentry_remove_auto_add','2026-11-29 11:32:14.842920'),(64,'admin','0003_logentry_add_action_flag_choices','2026-11-29 11:32:14.866611'),(65,'documents','0001_initial','2026-11-29 11:32:15.361582'),(66,'documents','0002_resourcelink','2026-11-29 11:32:15.623752'),(67,'documents','0003_organization','2026-11-29 11:32:17.125971'),(68,'projects','0015_release_approvals_and_goals','2026-11-29 11:32:17.737598'),(69,'projects','0016_project_access_requests','2026-11-29 11:32:18.197029'),(70,'projects','0017_projectworkflowgraph','2026-11-29 11:32:18.500429'),(71,'sessions','0001_initial','2026-11-29 11:32:18.575933'),(72,'tasks','0019_planning_links_and_integrity','2026-11-29 11:32:20.326985'),(73,'tasks','0020_preserve_task_authorship','2026-11-29 11:32:20.751346'),(74,'tasks','0021_task_wishlist','2026-11-29 11:32:20.929576'),(75,'tasks','0022_sprint_team_capacity','2026-11-29 11:32:21.607940'),(76,'tasks','0023_task_task_project_rank_created_idx_and_more','2026-11-29 11:32:21.816394'),(77,'tasks','0024_mysql_conditional_uniqueness','2026-11-29 11:32:22.211498');
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `django_session` (
  `session_key` varchar(40) NOT NULL,
  `session_data` longtext NOT NULL,
  `expire_date` datetime(6) NOT NULL,
  PRIMARY KEY (`session_key`),
  KEY `django_session_expire_date_a5c62663` (`expire_date`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `documents_document` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `name` varchar(255) NOT NULL,
  `file` varchar(100) NOT NULL,
  `size` bigint unsigned NOT NULL,
  `content_type` varchar(150) NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `owner_id` bigint DEFAULT NULL,
  `project_id` bigint DEFAULT NULL,
  `folder_id` bigint DEFAULT NULL,
  `organization_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  KEY `documents_document_owner_id_04d2b723_fk_accounts_user_id` (`owner_id`),
  KEY `documents_document_project_id_4c5c366d_fk_projects_project_id` (`project_id`),
  KEY `documents_document_folder_id_f2e8c7fd_fk_documents_folder_id` (`folder_id`),
  KEY `documents_document_organization_id_7e44e97d_fk_accounts_` (`organization_id`),
  CONSTRAINT `documents_document_folder_id_f2e8c7fd_fk_documents_folder_id` FOREIGN KEY (`folder_id`) REFERENCES `documents_folder` (`id`),
  CONSTRAINT `documents_document_organization_id_7e44e97d_fk_accounts_` FOREIGN KEY (`organization_id`) REFERENCES `accounts_organization` (`id`),
  CONSTRAINT `documents_document_owner_id_04d2b723_fk_accounts_user_id` FOREIGN KEY (`owner_id`) REFERENCES `accounts_user` (`id`),
  CONSTRAINT `documents_document_project_id_4c5c366d_fk_projects_project_id` FOREIGN KEY (`project_id`) REFERENCES `projects_project` (`id`),
  CONSTRAINT `documents_document_chk_1` CHECK ((`size` >= 0))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `documents_folder` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `name` varchar(120) NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `owner_id` bigint DEFAULT NULL,
  `parent_id` bigint DEFAULT NULL,
  `project_id` bigint DEFAULT NULL,
  `organization_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  KEY `documents_folder_owner_id_679a94cf_fk_accounts_user_id` (`owner_id`),
  KEY `documents_folder_parent_id_55715a39_fk_documents_folder_id` (`parent_id`),
  KEY `documents_folder_project_id_add4e199_fk_projects_project_id` (`project_id`),
  KEY `documents_folder_organization_id_4dd05576_fk_accounts_` (`organization_id`),
  CONSTRAINT `documents_folder_organization_id_4dd05576_fk_accounts_` FOREIGN KEY (`organization_id`) REFERENCES `accounts_organization` (`id`),
  CONSTRAINT `documents_folder_owner_id_679a94cf_fk_accounts_user_id` FOREIGN KEY (`owner_id`) REFERENCES `accounts_user` (`id`),
  CONSTRAINT `documents_folder_parent_id_55715a39_fk_documents_folder_id` FOREIGN KEY (`parent_id`) REFERENCES `documents_folder` (`id`),
  CONSTRAINT `documents_folder_project_id_add4e199_fk_projects_project_id` FOREIGN KEY (`project_id`) REFERENCES `projects_project` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `documents_resourcelink` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `name` varchar(160) NOT NULL,
  `url` varchar(2000) NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `folder_id` bigint DEFAULT NULL,
  `owner_id` bigint DEFAULT NULL,
  `project_id` bigint DEFAULT NULL,
  `organization_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  KEY `documents_resourcelink_folder_id_ec7d7810_fk_documents_folder_id` (`folder_id`),
  KEY `documents_resourcelink_owner_id_6f381551_fk_accounts_user_id` (`owner_id`),
  KEY `documents_resourceli_project_id_d778d00d_fk_projects_` (`project_id`),
  KEY `documents_resourceli_organization_id_822b0f74_fk_accounts_` (`organization_id`),
  CONSTRAINT `documents_resourceli_organization_id_822b0f74_fk_accounts_` FOREIGN KEY (`organization_id`) REFERENCES `accounts_organization` (`id`),
  CONSTRAINT `documents_resourceli_project_id_d778d00d_fk_projects_` FOREIGN KEY (`project_id`) REFERENCES `projects_project` (`id`),
  CONSTRAINT `documents_resourcelink_folder_id_ec7d7810_fk_documents_folder_id` FOREIGN KEY (`folder_id`) REFERENCES `documents_folder` (`id`),
  CONSTRAINT `documents_resourcelink_owner_id_6f381551_fk_accounts_user_id` FOREIGN KEY (`owner_id`) REFERENCES `accounts_user` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `projects_planningitem` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `kind` varchar(12) NOT NULL,
  `name` varchar(160) NOT NULL,
  `description` longtext NOT NULL,
  `status` varchar(20) NOT NULL,
  `target_date` date DEFAULT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `created_by_id` bigint DEFAULT NULL,
  `organization_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  KEY `projects_planningitem_created_by_id_a32beb11_fk_accounts_user_id` (`created_by_id`),
  KEY `planning_org_kind_idx` (`organization_id`,`kind`),
  CONSTRAINT `projects_planningite_organization_id_25d1f549_fk_accounts_` FOREIGN KEY (`organization_id`) REFERENCES `accounts_organization` (`id`),
  CONSTRAINT `projects_planningitem_created_by_id_a32beb11_fk_accounts_user_id` FOREIGN KEY (`created_by_id`) REFERENCES `accounts_user` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `projects_planningitem_release_goals` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `from_planningitem_id` bigint NOT NULL,
  `to_planningitem_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `projects_planningitem_re_from_planningitem_id_to__d17d7b15_uniq` (`from_planningitem_id`,`to_planningitem_id`),
  KEY `projects_planningite_to_planningitem_id_9c5ae084_fk_projects_` (`to_planningitem_id`),
  CONSTRAINT `projects_planningite_from_planningitem_id_78d6c2b9_fk_projects_` FOREIGN KEY (`from_planningitem_id`) REFERENCES `projects_planningitem` (`id`),
  CONSTRAINT `projects_planningite_to_planningitem_id_9c5ae084_fk_projects_` FOREIGN KEY (`to_planningitem_id`) REFERENCES `projects_planningitem` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `projects_planningitem_tasks` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `planningitem_id` bigint NOT NULL,
  `task_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `projects_planningitem_ta_planningitem_id_task_id_6bf665b3_uniq` (`planningitem_id`,`task_id`),
  KEY `projects_planningitem_tasks_task_id_46ae0409_fk_tasks_task_id` (`task_id`),
  CONSTRAINT `projects_planningite_planningitem_id_999a0224_fk_projects_` FOREIGN KEY (`planningitem_id`) REFERENCES `projects_planningitem` (`id`),
  CONSTRAINT `projects_planningitem_tasks_task_id_46ae0409_fk_tasks_task_id` FOREIGN KEY (`task_id`) REFERENCES `tasks_task` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `projects_project` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `name` varchar(255) NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `description` longtext NOT NULL,
  `end_date` date DEFAULT NULL,
  `expected_start_date` date DEFAULT NULL,
  `status` varchar(20) NOT NULL,
  `organization_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  KEY `projects_project_organization_id_c93e5ca2_fk_accounts_` (`organization_id`),
  CONSTRAINT `projects_project_organization_id_c93e5ca2_fk_accounts_` FOREIGN KEY (`organization_id`) REFERENCES `accounts_organization` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `projects_projectaccessrequest` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `requested_role` varchar(20) NOT NULL,
  `reason` varchar(1000) NOT NULL,
  `status` varchar(12) NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `project_id` bigint NOT NULL,
  `requester_id` bigint NOT NULL,
  `reviewed_by_id` bigint DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `unique_project_access_request` (`project_id`,`requester_id`),
  KEY `projects_projectacce_requester_id_c06da67a_fk_accounts_` (`requester_id`),
  KEY `projects_projectacce_reviewed_by_id_a5ad544b_fk_accounts_` (`reviewed_by_id`),
  CONSTRAINT `projects_projectacce_project_id_9efb412c_fk_projects_` FOREIGN KEY (`project_id`) REFERENCES `projects_project` (`id`),
  CONSTRAINT `projects_projectacce_requester_id_c06da67a_fk_accounts_` FOREIGN KEY (`requester_id`) REFERENCES `accounts_user` (`id`),
  CONSTRAINT `projects_projectacce_reviewed_by_id_a5ad544b_fk_accounts_` FOREIGN KEY (`reviewed_by_id`) REFERENCES `accounts_user` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `projects_projectmembership` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `created_at` datetime(6) NOT NULL,
  `project_id` bigint NOT NULL,
  `user_id` bigint NOT NULL,
  `role_id` bigint NOT NULL,
  `removal_date` date DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `unique_user_per_project` (`project_id`,`user_id`),
  KEY `projects_projectmembership_user_id_aed8d123_fk_accounts_user_id` (`user_id`),
  KEY `projects_projectmemb_role_id_af989934_fk_projects_` (`role_id`),
  CONSTRAINT `projects_projectmemb_project_id_ec39ff46_fk_projects_` FOREIGN KEY (`project_id`) REFERENCES `projects_project` (`id`),
  CONSTRAINT `projects_projectmemb_role_id_af989934_fk_projects_` FOREIGN KEY (`role_id`) REFERENCES `projects_projectrole` (`id`),
  CONSTRAINT `projects_projectmembership_user_id_aed8d123_fk_accounts_user_id` FOREIGN KEY (`user_id`) REFERENCES `accounts_user` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `projects_projectrole` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `role_name` varchar(20) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `role_name` (`role_name`)
) ENGINE=InnoDB AUTO_INCREMENT=6 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

INSERT INTO `projects_projectrole` VALUES (2,'admin'),(3,'member'),(1,'owner'),(5,'siteadmin'),(4,'viewer');
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `projects_projectworkflowgraph` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `kind` varchar(12) NOT NULL,
  `graph` json NOT NULL,
  `enabled` tinyint(1) NOT NULL,
  `revision` int unsigned NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `project_id` bigint NOT NULL,
  `updated_by_id` bigint DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `unique_project_workflow_graph` (`project_id`,`kind`),
  KEY `projects_projectwork_updated_by_id_6f5414fd_fk_accounts_` (`updated_by_id`),
  CONSTRAINT `projects_projectwork_project_id_3db6b736_fk_projects_` FOREIGN KEY (`project_id`) REFERENCES `projects_project` (`id`),
  CONSTRAINT `projects_projectwork_updated_by_id_6f5414fd_fk_accounts_` FOREIGN KEY (`updated_by_id`) REFERENCES `accounts_user` (`id`),
  CONSTRAINT `projects_projectworkflowgraph_chk_1` CHECK ((`revision` >= 0))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `projects_releaseapproval` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `position` smallint unsigned NOT NULL,
  `name` varchar(100) NOT NULL,
  `status` varchar(24) NOT NULL,
  `note` longtext NOT NULL,
  `decided_at` datetime(6) DEFAULT NULL,
  `approver_id` bigint DEFAULT NULL,
  `release_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `unique_release_approval_position` (`release_id`,`position`),
  KEY `projects_releaseappr_approver_id_a43af1c1_fk_accounts_` (`approver_id`),
  CONSTRAINT `projects_releaseappr_approver_id_a43af1c1_fk_accounts_` FOREIGN KEY (`approver_id`) REFERENCES `accounts_user` (`id`),
  CONSTRAINT `projects_releaseappr_release_id_fb3a7743_fk_projects_` FOREIGN KEY (`release_id`) REFERENCES `projects_planningitem` (`id`),
  CONSTRAINT `projects_releaseapproval_chk_1` CHECK ((`position` >= 0))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `tasks_agileboard` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `name` varchar(100) NOT NULL,
  `board_type` varchar(12) NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `project_id` bigint NOT NULL,
  `description` longtext NOT NULL,
  `is_archived` tinyint(1) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `owner_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  KEY `tasks_agileboard_project_id_2965d074_fk_projects_project_id` (`project_id`),
  KEY `tasks_agileboard_owner_id_85ac6287_fk_accounts_user_id` (`owner_id`),
  CONSTRAINT `tasks_agileboard_owner_id_85ac6287_fk_accounts_user_id` FOREIGN KEY (`owner_id`) REFERENCES `accounts_user` (`id`),
  CONSTRAINT `tasks_agileboard_project_id_2965d074_fk_projects_project_id` FOREIGN KEY (`project_id`) REFERENCES `projects_project` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `tasks_agileboard_members` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `agileboard_id` bigint NOT NULL,
  `user_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `tasks_agileboard_members_agileboard_id_user_id_b9affbfe_uniq` (`agileboard_id`,`user_id`),
  KEY `tasks_agileboard_members_user_id_2c7edebe_fk_accounts_user_id` (`user_id`),
  CONSTRAINT `tasks_agileboard_mem_agileboard_id_a73cd141_fk_tasks_agi` FOREIGN KEY (`agileboard_id`) REFERENCES `tasks_agileboard` (`id`),
  CONSTRAINT `tasks_agileboard_members_user_id_2c7edebe_fk_accounts_user_id` FOREIGN KEY (`user_id`) REFERENCES `accounts_user` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `tasks_boardcolumn` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `name` varchar(80) NOT NULL,
  `key` varchar(40) NOT NULL,
  `position` smallint unsigned NOT NULL,
  `wip_limit` smallint unsigned DEFAULT NULL,
  `project_id` bigint NOT NULL,
  `group_name` varchar(80) NOT NULL,
  `board_id` bigint DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `unique_agile_board_column_key` (`board_id`,`key`),
  UNIQUE KEY `unique_project_board_column_key` (((case when (`board_id` is null) then `project_id` end)),`key`),
  KEY `tasks_boardcolumn_key_9b5f2177` (`key`),
  KEY `tasks_boardcolumn_project_id_d746d8f9` (`project_id`),
  CONSTRAINT `tasks_boardcolumn_board_id_e756002b_fk_tasks_agileboard_id` FOREIGN KEY (`board_id`) REFERENCES `tasks_agileboard` (`id`),
  CONSTRAINT `tasks_boardcolumn_project_id_d746d8f9_fk_projects_project_id` FOREIGN KEY (`project_id`) REFERENCES `projects_project` (`id`),
  CONSTRAINT `tasks_boardcolumn_chk_1` CHECK ((`position` >= 0)),
  CONSTRAINT `tasks_boardcolumn_chk_2` CHECK ((`wip_limit` >= 0))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `tasks_boardcolumnstatus` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `position` smallint unsigned NOT NULL,
  `column_id` bigint NOT NULL,
  `status_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `unique_status_per_board_column` (`column_id`,`status_id`),
  KEY `tasks_boardcolumnsta_status_id_d46bf41f_fk_tasks_wor` (`status_id`),
  CONSTRAINT `tasks_boardcolumnsta_column_id_07957df2_fk_tasks_boa` FOREIGN KEY (`column_id`) REFERENCES `tasks_boardcolumn` (`id`),
  CONSTRAINT `tasks_boardcolumnsta_status_id_d46bf41f_fk_tasks_wor` FOREIGN KEY (`status_id`) REFERENCES `tasks_workflowstatus` (`id`),
  CONSTRAINT `tasks_boardcolumnstatus_chk_1` CHECK ((`position` >= 0))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `tasks_estimationimport` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `run_id` varchar(80) NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `project_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `run_id` (`run_id`),
  KEY `tasks_estimationimpo_project_id_97029e2e_fk_projects_` (`project_id`),
  CONSTRAINT `tasks_estimationimpo_project_id_97029e2e_fk_projects_` FOREIGN KEY (`project_id`) REFERENCES `projects_project` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `tasks_estimationimport_tasks` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `estimationimport_id` bigint NOT NULL,
  `task_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `tasks_estimationimport_t_estimationimport_id_task_ff788f57_uniq` (`estimationimport_id`,`task_id`),
  KEY `tasks_estimationimport_tasks_task_id_2f82874d_fk_tasks_task_id` (`task_id`),
  CONSTRAINT `tasks_estimationimpo_estimationimport_id_c1dfec32_fk_tasks_est` FOREIGN KEY (`estimationimport_id`) REFERENCES `tasks_estimationimport` (`id`),
  CONSTRAINT `tasks_estimationimport_tasks_task_id_2f82874d_fk_tasks_task_id` FOREIGN KEY (`task_id`) REFERENCES `tasks_task` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `tasks_projectabsence` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `kind` varchar(12) NOT NULL,
  `start_date` date NOT NULL,
  `end_date` date NOT NULL,
  `day_fraction` decimal(2,1) NOT NULL,
  `note` varchar(120) NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `created_by_id` bigint DEFAULT NULL,
  `project_id` bigint NOT NULL,
  `user_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  KEY `tasks_projectabsence_created_by_id_7d445e99_fk_accounts_user_id` (`created_by_id`),
  KEY `tasks_projectabsence_project_id_d52eae17_fk_projects_project_id` (`project_id`),
  KEY `tasks_projectabsence_user_id_88680302_fk_accounts_user_id` (`user_id`),
  CONSTRAINT `tasks_projectabsence_created_by_id_7d445e99_fk_accounts_user_id` FOREIGN KEY (`created_by_id`) REFERENCES `accounts_user` (`id`),
  CONSTRAINT `tasks_projectabsence_project_id_d52eae17_fk_projects_project_id` FOREIGN KEY (`project_id`) REFERENCES `projects_project` (`id`),
  CONSTRAINT `tasks_projectabsence_user_id_88680302_fk_accounts_user_id` FOREIGN KEY (`user_id`) REFERENCES `accounts_user` (`id`),
  CONSTRAINT `absence_dates_ordered` CHECK ((`end_date` >= `start_date`)),
  CONSTRAINT `absence_valid_fraction` CHECK ((`day_fraction` in (0.5,1)))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `tasks_projectholiday` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `name` varchar(80) NOT NULL,
  `start_date` date NOT NULL,
  `end_date` date NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `created_by_id` bigint DEFAULT NULL,
  `project_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  KEY `tasks_projectholiday_created_by_id_100153c2_fk_accounts_user_id` (`created_by_id`),
  KEY `tasks_projectholiday_project_id_de9d151b_fk_projects_project_id` (`project_id`),
  CONSTRAINT `tasks_projectholiday_created_by_id_100153c2_fk_accounts_user_id` FOREIGN KEY (`created_by_id`) REFERENCES `accounts_user` (`id`),
  CONSTRAINT `tasks_projectholiday_project_id_de9d151b_fk_projects_project_id` FOREIGN KEY (`project_id`) REFERENCES `projects_project` (`id`),
  CONSTRAINT `holiday_dates_ordered` CHECK ((`end_date` >= `start_date`))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `tasks_sprint` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `name` varchar(100) NOT NULL,
  `start_date` date DEFAULT NULL,
  `end_date` date DEFAULT NULL,
  `is_active` tinyint(1) NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `project_id` bigint NOT NULL,
  `is_closed` tinyint(1) NOT NULL,
  `capacity_points` smallint unsigned DEFAULT NULL,
  `goal` varchar(255) NOT NULL,
  `outcome_summary` longtext NOT NULL,
  `retrospective` longtext NOT NULL,
  `velocity_points` smallint unsigned DEFAULT NULL,
  `board_id` bigint DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `unique_open_active_sprint_per_board` (((case when ((0 <> `is_active`) and (0 = `is_closed`)) then `board_id` end))),
  KEY `tasks_sprint_project_id_91ee8371_fk_projects_project_id` (`project_id`),
  KEY `tasks_sprint_board_id_bfba6af5_fk_tasks_agileboard_id` (`board_id`),
  CONSTRAINT `tasks_sprint_board_id_bfba6af5_fk_tasks_agileboard_id` FOREIGN KEY (`board_id`) REFERENCES `tasks_agileboard` (`id`),
  CONSTRAINT `tasks_sprint_project_id_91ee8371_fk_projects_project_id` FOREIGN KEY (`project_id`) REFERENCES `projects_project` (`id`),
  CONSTRAINT `closed_sprint_cannot_be_active` CHECK (((`is_active` <> 0x01) or (`is_closed` <> 0x01))),
  CONSTRAINT `sprint_end_after_start` CHECK (((`start_date` is null) or (`end_date` is null) or (`end_date` >= `start_date`))),
  CONSTRAINT `tasks_sprint_chk_1` CHECK ((`capacity_points` >= 0)),
  CONSTRAINT `tasks_sprint_chk_2` CHECK ((`velocity_points` >= 0))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `tasks_sprintmembercapacity` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `baseline_points` decimal(5,1) DEFAULT NULL,
  `allocation_percent` smallint unsigned NOT NULL,
  `sprint_id` bigint NOT NULL,
  `user_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `unique_sprint_member_capacity` (`sprint_id`,`user_id`),
  KEY `tasks_sprintmembercapacity_user_id_1ff4e275_fk_accounts_user_id` (`user_id`),
  CONSTRAINT `tasks_sprintmembercapacity_sprint_id_ce38b2b4_fk_tasks_sprint_id` FOREIGN KEY (`sprint_id`) REFERENCES `tasks_sprint` (`id`),
  CONSTRAINT `tasks_sprintmembercapacity_user_id_1ff4e275_fk_accounts_user_id` FOREIGN KEY (`user_id`) REFERENCES `accounts_user` (`id`),
  CONSTRAINT `capacity_allocation_max_100` CHECK ((`allocation_percent` <= 100)),
  CONSTRAINT `capacity_baseline_range` CHECK (((`baseline_points` is null) or ((`baseline_points` >= 0) and (`baseline_points` <= 1000)))),
  CONSTRAINT `tasks_sprintmembercapacity_chk_1` CHECK ((`allocation_percent` >= 0))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `tasks_task` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `title` varchar(255) NOT NULL,
  `description` longtext NOT NULL,
  `status` varchar(40) NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `created_by_id` bigint DEFAULT NULL,
  `project_id` bigint NOT NULL,
  `assignee_id` bigint DEFAULT NULL,
  `blocked` tinyint(1) NOT NULL,
  `due_date` date DEFAULT NULL,
  `estimate` varchar(12) NOT NULL,
  `priority` varchar(20) NOT NULL,
  `rank` int unsigned NOT NULL,
  `ready_for_sprint` tinyint(1) NOT NULL,
  `tags` json NOT NULL DEFAULT (_utf8mb4'[]'),
  `work_type` varchar(20) NOT NULL,
  `sprint_id` bigint DEFAULT NULL,
  `completed_at` datetime(6) DEFAULT NULL,
  `started_at` datetime(6) DEFAULT NULL,
  `parent_id` bigint DEFAULT NULL,
  `blocked_since` datetime(6) DEFAULT NULL,
  `definition_done` json NOT NULL DEFAULT (_utf8mb4'[{"key": "acceptance", "label": "Acceptance criteria met", "done": false}, {"key": "tests", "label": "Tests pass", "done": false}, {"key": "review", "label": "Peer review complete", "done": false}, {"key": "docs", "label": "Documentation updated", "done": false}]'),
  `escalated` tinyint(1) NOT NULL,
  `planned_start_date` date DEFAULT NULL,
  `roadmap_color` varchar(7) NOT NULL,
  `is_wishlisted` tinyint(1) NOT NULL,
  PRIMARY KEY (`id`),
  KEY `tasks_task_sprint_id_20dce386_fk_tasks_sprint_id` (`sprint_id`),
  KEY `tasks_task_parent_id_ee6a2001_fk_tasks_task_id` (`parent_id`),
  KEY `task_project_status_rank_idx` (`project_id`,`status`,`rank`),
  KEY `task_assignee_due_idx` (`assignee_id`,`due_date`),
  KEY `tasks_task_created_by_id_1345568a_fk_accounts_user_id` (`created_by_id`),
  KEY `task_project_rank_created_idx` (`project_id`,`rank`,`created_at`,`id`),
  CONSTRAINT `tasks_task_assignee_id_2c3ca866_fk_accounts_user_id` FOREIGN KEY (`assignee_id`) REFERENCES `accounts_user` (`id`),
  CONSTRAINT `tasks_task_created_by_id_1345568a_fk_accounts_user_id` FOREIGN KEY (`created_by_id`) REFERENCES `accounts_user` (`id`),
  CONSTRAINT `tasks_task_parent_id_ee6a2001_fk_tasks_task_id` FOREIGN KEY (`parent_id`) REFERENCES `tasks_task` (`id`),
  CONSTRAINT `tasks_task_project_id_a2815f0c_fk_projects_project_id` FOREIGN KEY (`project_id`) REFERENCES `projects_project` (`id`),
  CONSTRAINT `tasks_task_sprint_id_20dce386_fk_tasks_sprint_id` FOREIGN KEY (`sprint_id`) REFERENCES `tasks_sprint` (`id`),
  CONSTRAINT `task_delivery_after_start` CHECK (((`planned_start_date` is null) or (`due_date` is null) or (`due_date` >= `planned_start_date`))),
  CONSTRAINT `tasks_task_chk_1` CHECK ((`rank` >= 0))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `tasks_task_blocked_by` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `from_task_id` bigint NOT NULL,
  `to_task_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `tasks_task_blocked_by_from_task_id_to_task_id_66ab422c_uniq` (`from_task_id`,`to_task_id`),
  KEY `tasks_task_blocked_by_to_task_id_bb752c85_fk_tasks_task_id` (`to_task_id`),
  CONSTRAINT `tasks_task_blocked_by_from_task_id_afa68eb3_fk_tasks_task_id` FOREIGN KEY (`from_task_id`) REFERENCES `tasks_task` (`id`),
  CONSTRAINT `tasks_task_blocked_by_to_task_id_bb752c85_fk_tasks_task_id` FOREIGN KEY (`to_task_id`) REFERENCES `tasks_task` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `tasks_task_related_tasks` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `from_task_id` bigint NOT NULL,
  `to_task_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `tasks_task_related_tasks_from_task_id_to_task_id_0706202b_uniq` (`from_task_id`,`to_task_id`),
  KEY `tasks_task_related_tasks_to_task_id_ba31a328_fk_tasks_task_id` (`to_task_id`),
  CONSTRAINT `tasks_task_related_tasks_from_task_id_0b28524a_fk_tasks_task_id` FOREIGN KEY (`from_task_id`) REFERENCES `tasks_task` (`id`),
  CONSTRAINT `tasks_task_related_tasks_to_task_id_ba31a328_fk_tasks_task_id` FOREIGN KEY (`to_task_id`) REFERENCES `tasks_task` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `tasks_taskcomment` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `content` longtext NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `author_id` bigint DEFAULT NULL,
  `task_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  KEY `tasks_taskcomment_author_id_74ce12bd_fk_accounts_user_id` (`author_id`),
  KEY `comment_task_created_idx` (`task_id`,`created_at`,`id`),
  CONSTRAINT `tasks_taskcomment_author_id_74ce12bd_fk_accounts_user_id` FOREIGN KEY (`author_id`) REFERENCES `accounts_user` (`id`),
  CONSTRAINT `tasks_taskcomment_task_id_36403ad8_fk_tasks_task_id` FOREIGN KEY (`task_id`) REFERENCES `tasks_task` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `tasks_taskhistory` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `action` varchar(40) NOT NULL,
  `changes` json NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `actor_id` bigint DEFAULT NULL,
  `task_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  KEY `tasks_taskhistory_actor_id_d792e56d_fk_accounts_user_id` (`actor_id`),
  KEY `history_task_created_idx` (`task_id`,`created_at` DESC,`id` DESC),
  CONSTRAINT `tasks_taskhistory_actor_id_d792e56d_fk_accounts_user_id` FOREIGN KEY (`actor_id`) REFERENCES `accounts_user` (`id`),
  CONSTRAINT `tasks_taskhistory_task_id_3c50c29d_fk_tasks_task_id` FOREIGN KEY (`task_id`) REFERENCES `tasks_task` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `tasks_workflowstatus` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `key` varchar(40) NOT NULL,
  `name` varchar(80) NOT NULL,
  `position` smallint unsigned NOT NULL,
  `is_system` tinyint(1) NOT NULL,
  `project_id` bigint DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `unique_workflow_status_key_per_project` (`project_id`,`key`),
  UNIQUE KEY `unique_shared_workflow_status_key` (((case when (`project_id` is null) then 1 end)),`key`),
  KEY `tasks_workflowstatus_key_464ec09e` (`key`),
  CONSTRAINT `tasks_workflowstatus_project_id_2861dc08_fk_projects_project_id` FOREIGN KEY (`project_id`) REFERENCES `projects_project` (`id`),
  CONSTRAINT `tasks_workflowstatus_chk_1` CHECK ((`position` >= 0))
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

INSERT INTO `tasks_workflowstatus` VALUES (1,'backlog','Backlog',0,1,NULL),(2,'todo','To Do',1,1,NULL),(3,'in_progress','In Progress',2,1,NULL),(4,'review','Review',3,1,NULL),(5,'waiting','Waiting',4,1,NULL),(6,'done','Done',5,1,NULL);
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

