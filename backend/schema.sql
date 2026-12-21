-- =====================================================================
-- AI-First CRM :: HCP Module :: MySQL Schema (run in MySQL Workbench)
-- =====================================================================

CREATE DATABASE IF NOT EXISTS hcp_crm
  CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE hcp_crm;

-- ---------------------------------------------------------------------
-- Field Representatives (the CRM users)
-- ---------------------------------------------------------------------
CREATE TABLE reps (
    rep_id          INT AUTO_INCREMENT PRIMARY KEY,
    full_name       VARCHAR(120) NOT NULL,
    email           VARCHAR(150) NOT NULL UNIQUE,
    territory       VARCHAR(120),
    created_at      DATETIME DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- Healthcare Professionals
-- ---------------------------------------------------------------------
CREATE TABLE hcps (
    hcp_id          INT AUTO_INCREMENT PRIMARY KEY,
    full_name       VARCHAR(150) NOT NULL,
    specialty       VARCHAR(120),
    institution     VARCHAR(200),
    email           VARCHAR(150),
    phone           VARCHAR(30),
    tier            ENUM('A','B','C') DEFAULT 'B',
    created_at      DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_hcp_name (full_name)
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- Marketing / promotional materials that can be shared
-- ---------------------------------------------------------------------
CREATE TABLE materials (
    material_id     INT AUTO_INCREMENT PRIMARY KEY,
    name            VARCHAR(200) NOT NULL,
    material_type   ENUM('Brochure','Clinical Study','Detail Aid','Video','Other') DEFAULT 'Brochure',
    product_name    VARCHAR(150),
    active          BOOLEAN DEFAULT TRUE
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- Product samples that can be distributed
-- ---------------------------------------------------------------------
CREATE TABLE samples (
    sample_id       INT AUTO_INCREMENT PRIMARY KEY,
    product_name    VARCHAR(150) NOT NULL,
    lot_number      VARCHAR(60),
    units_in_stock  INT DEFAULT 0
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- Core interaction log (created via form OR chat/agent)
-- ---------------------------------------------------------------------
CREATE TABLE interactions (
    interaction_id      INT AUTO_INCREMENT PRIMARY KEY,
    hcp_id               INT NOT NULL,
    rep_id                INT NOT NULL,
    interaction_type      ENUM('Meeting','Call','Email','Conference','Virtual') DEFAULT 'Meeting',
    interaction_datetime   DATETIME NOT NULL,
    attendees              TEXT,                      -- comma separated / JSON list
    topics_discussed       TEXT,
    sentiment               ENUM('Positive','Neutral','Negative') DEFAULT 'Neutral',
    outcomes                 TEXT,
    follow_up_actions         TEXT,
    source                     ENUM('form','chat') DEFAULT 'form',
    raw_transcript              TEXT,                  -- original free-text/voice note if via chat
    created_by_agent              BOOLEAN DEFAULT FALSE,
    created_at                     DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at                      DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT fk_interaction_hcp FOREIGN KEY (hcp_id) REFERENCES hcps(hcp_id) ON DELETE CASCADE,
    CONSTRAINT fk_interaction_rep FOREIGN KEY (rep_id) REFERENCES reps(rep_id) ON DELETE CASCADE,
    INDEX idx_interaction_hcp (hcp_id),
    INDEX idx_interaction_datetime (interaction_datetime)
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- Materials shared during an interaction (many-to-many)
-- ---------------------------------------------------------------------
CREATE TABLE interaction_materials (
    interaction_id  INT NOT NULL,
    material_id     INT NOT NULL,
    PRIMARY KEY (interaction_id, material_id),
    CONSTRAINT fk_im_interaction FOREIGN KEY (interaction_id) REFERENCES interactions(interaction_id) ON DELETE CASCADE,
    CONSTRAINT fk_im_material FOREIGN KEY (material_id) REFERENCES materials(material_id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- Samples distributed during an interaction (many-to-many + quantity)
-- ---------------------------------------------------------------------
CREATE TABLE interaction_samples (
    interaction_id  INT NOT NULL,
    sample_id       INT NOT NULL,
    quantity        INT DEFAULT 1,
    PRIMARY KEY (interaction_id, sample_id),
    CONSTRAINT fk_is_interaction FOREIGN KEY (interaction_id) REFERENCES interactions(interaction_id) ON DELETE CASCADE,
    CONSTRAINT fk_is_sample FOREIGN KEY (sample_id) REFERENCES samples(sample_id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- AI-generated follow-up suggestions (from the LangGraph agent)
-- ---------------------------------------------------------------------
CREATE TABLE follow_up_suggestions (
    suggestion_id   INT AUTO_INCREMENT PRIMARY KEY,
    interaction_id  INT NOT NULL,
    suggestion_text VARCHAR(500) NOT NULL,
    accepted        BOOLEAN DEFAULT FALSE,
    created_at      DATETIME DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_suggestion_interaction FOREIGN KEY (interaction_id) REFERENCES interactions(interaction_id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- Chat/agent conversation log (audit trail of the AI assistant)
-- ---------------------------------------------------------------------
CREATE TABLE agent_conversations (
    conversation_id  INT AUTO_INCREMENT PRIMARY KEY,
    rep_id           INT NOT NULL,
    interaction_id   INT NULL,
    role             ENUM('user','assistant','tool') NOT NULL,
    content          TEXT,
    tool_name        VARCHAR(100) NULL,
    created_at       DATETIME DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_conv_rep FOREIGN KEY (rep_id) REFERENCES reps(rep_id) ON DELETE CASCADE,
    CONSTRAINT fk_conv_interaction FOREIGN KEY (interaction_id) REFERENCES interactions(interaction_id) ON DELETE SET NULL
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- Seed data (optional, for demo purposes)
-- ---------------------------------------------------------------------
INSERT INTO reps (full_name, email, territory) VALUES
  ('Aisha Verma', 'aisha.verma@example.com', 'West Zone');

INSERT INTO hcps (full_name, specialty, institution, email, tier) VALUES
  ('Dr. Rohan Sharma', 'Oncology', 'City Hospital', 'r.sharma@example.com', 'A'),
  ('Dr. Neha Kapoor', 'Cardiology', 'Metro Clinic', 'n.kapoor@example.com', 'B');

INSERT INTO materials (name, material_type, product_name) VALUES
  ('OncoBoost Phase III Study PDF', 'Clinical Study', 'OncoBoost'),
  ('OncoBoost Product Brochure', 'Brochure', 'OncoBoost');

INSERT INTO samples (product_name, lot_number, units_in_stock) VALUES
  ('OncoBoost 50mg', 'LOT2026A', 200);
