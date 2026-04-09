from sqlalchemy import create_engine, Column, Integer, String, Date, ForeignKey, func, text
from sqlalchemy.orm import declarative_base, sessionmaker, relationship
from datetime import datetime

Base = declarative_base()

class Group(Base):
    __tablename__ = 'GROUPS'
    groups_id = Column(Integer, primary_key=True, autoincrement=True)
    groups_name = Column(String(32))
    course = Column(Integer)
    students = relationship('Student', back_populates='group')
    plans = relationship('Plan', back_populates='group')

    def __repr__(self):
        return f"<Group(id={self.groups_id}, name={self.groups_name!r}, course={self.course})>"

class Student(Base):
    __tablename__ = 'STUDENTS'
    students_id = Column(Integer, primary_key=True, autoincrement=True)
    students_name = Column(String(32))
    students_surname = Column(String(32))
    students_fathername = Column(String(32))
    students_birthday = Column(Date)
    students_group_name = Column(Integer, ForeignKey('GROUPS.groups_id'))
    group = relationship('Group', back_populates='students')

    def __repr__(self):
        return f"<Student(id={self.students_id}, name={self.students_name!r}, surname={self.students_surname!r})>"

class Subject(Base):
    __tablename__ = 'SUBJECTS'
    subject_id = Column(Integer, primary_key=True, autoincrement=True)
    subject_name = Column(String(64))
    subject_hours = Column(Integer)
    examination_type = Column(String(8), nullable=True)
    plans = relationship('Plan', back_populates='subject')

    def __repr__(self):
        return f"<Subject(id={self.subject_id}, name={self.subject_name!r}, hours={self.subject_hours})>"

class Plan(Base):
    __tablename__ = 'PLANS'
    subject_id = Column(Integer, ForeignKey('SUBJECTS.subject_id'), primary_key=True)
    group_id = Column(Integer, ForeignKey('GROUPS.groups_id'))
    subject = relationship('Subject', back_populates='plans')
    group = relationship('Group', back_populates='plans')

    def __repr__(self):
        return f"<Plan(group_id={self.group_id}, subject_id={self.subject_id})>"

DATABASE_URL = r"mssql+pyodbc://@localhost/LAB2?driver=ODBC+Driver+17+for+SQL+Server&trusted_connection=yes"
engine = create_engine(DATABASE_URL, echo=True)
Session = sessionmaker(bind=engine)

def create_tables():
    Base.metadata.create_all(engine)

def clear_tables(session):
    session.query(Plan).delete()
    session.query(Student).delete()
    session.query(Group).delete()
    session.query(Subject).delete()
    session.commit()

def reset_identity(session):
    session.execute(text("DBCC CHECKIDENT ('GROUPS', RESEED, 0)"))
    session.execute(text("DBCC CHECKIDENT ('STUDENTS', RESEED, 0)"))
    session.execute(text("DBCC CHECKIDENT ('SUBJECTS', RESEED, 0)"))
    session.execute(text("DBCC CHECKIDENT ('PLANS', RESEED, 0)"))
    session.commit()

def populate_groups(session):
    groups = [
        Group(groups_name='ПО135', course=1),
        Group(groups_name='ПО235', course=2),
        Group(groups_name='ПО335', course=3),
    ]
    session.add_all(groups)
    session.commit()
    return session.query(Group).all()

def populate_students(session):
    students = [
        Student(students_name='Павел', students_surname='Федоренко',
                students_fathername='Ростиславович', students_birthday=datetime(1997, 12, 25).date(),
                students_group_name=1),
        Student(students_name='Обдул', students_surname='Зингел',
                students_fathername='', students_birthday=datetime(1985, 12, 25).date(),
                students_group_name=1),
        Student(students_name='Нисур', students_surname='Савицкаян',
                students_fathername='', students_birthday=datetime(1987, 9, 22).date(),
                students_group_name=2),
        Student(students_name='Михаил', students_surname='Ковальчук',
                students_fathername='Егеньевич', students_birthday=datetime(1992, 6, 17).date(),
                students_group_name=2),
        Student(students_name='Тимофей', students_surname='Ковриго',
                students_fathername='Русланович', students_birthday=datetime(1992, 5, 13).date(),
                students_group_name=3),
        Student(students_name='Нурсул', students_surname='Шарапо',
                students_fathername='', students_birthday=datetime(1992, 8, 14).date(),
                students_group_name=3),
    ]
    session.add_all(students)
    session.commit()

def populate_subjects(session):
    subjects = [
        Subject(subject_name='Физика', subject_hours=200),
        Subject(subject_name='Математика', subject_hours=120),
        Subject(subject_name='Основы алгоритмизации', subject_hours=70),
        Subject(subject_name='Проектирование БД', subject_hours=130),
        Subject(subject_name='Средства визуального программирования', subject_hours=90),
        Subject(subject_name='Объектно-ориентированное программирование', subject_hours=70),
    ]
    session.add_all(subjects)
    session.commit()

def populate_plans(session):
    plans = [
        Plan(group_id=1, subject_id=1),
        Plan(group_id=1, subject_id=2),
        Plan(group_id=2, subject_id=3),
        Plan(group_id=2, subject_id=4),
        Plan(group_id=3, subject_id=5),
        Plan(group_id=3, subject_id=6),
    ]
    session.add_all(plans)
    session.commit()

def add_new_group(session):
    new_group = Group(groups_name='ПО134', course=1)
    session.add(new_group)
    session.commit()

    group_4 = session.query(Group).filter(Group.groups_name == 'ПО134').first()
    group_4_id = group_4.groups_id

    students_to_update = session.query(Student).filter(Student.students_group_name == 1).all()
    for student in students_to_update:
        student.students_group_name = group_4_id

    plans_to_update = session.query(Plan).filter(Plan.group_id == 1).all()
    for plan in plans_to_update:
        plan.group_id = group_4_id

    session.commit()

def delete_group(session):
    group_to_delete = session.query(Group).filter(Group.groups_name == 'ПО135').first()
    if group_to_delete:
        session.delete(group_to_delete)
        session.commit()

def update_subjects(session):
    session.query(Subject).filter(
        Subject.subject_name == 'Средства визуального программирования'
    ).update({'subject_hours': 120})

    session.query(Subject).filter(
        Subject.subject_name == 'Объектно-ориентированное программирование'
    ).update({'subject_hours': 100})

    session.commit()

def add_examination_type(session):
    session.query(Subject).update({'examination_type': 'Экзамен'})
    session.query(Subject).filter(
        Subject.subject_name == 'Основы алгоритмизации'
    ).update({'examination_type': 'Зачёт'})

    session.commit()

def print_all_data(session):
    print("\n=== GROUPS ===")
    groups = session.query(Group).all()
    for group in groups:
        print(f"  {group}")

    print("\n=== STUDENTS ===")
    students = session.query(Student).all()
    for student in students:
        print(f"  {student}")

    print("\n=== SUBJECTS ===")
    subjects = session.query(Subject).all()
    for subject in subjects:
        print(f"  {subject}")

    print("\n=== PLANS ===")
    plans = session.query(Plan).all()
    for plan in plans:
        print(f"  {plan}")

def main():
    try:
        session = Session()
        create_tables()
        populate_groups(session)
        populate_students(session)
        populate_subjects(session)
        populate_plans(session)
        print_all_data(session)
        session.commit()
        session.close()
    except Exception as e:
        print(f"Error: {e}")
        session.rollback()
        session.close()

if __name__ == "__main__":
    main()