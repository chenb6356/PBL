"""
关联现有用户账户到教师 - 任务 19.2

这个脚本检查是否有现有用户账户可以关联到教师
"""
import os
import sys
from app import create_app, db
from app.config import config
from app.models.user import User
from app.models.teacher import Teacher

# Get environment
env = os.getenv('FLASK_ENV', 'development')
app = create_app(config[env])


def find_and_link_accounts():
    """查找并关联现有账户"""
    print("\n" + "="*60)
    print("关联现有用户账户到教师")
    print("="*60)
    
    with app.app_context():
        try:
            # 查找所有没有关联的教师
            teachers = Teacher.query.filter(Teacher.user_id.is_(None)).all()
            print(f"\n找到 {len(teachers)} 个未关联的教师")
            
            if not teachers:
                print("✓ 所有教师都已关联用户账户")
                return []
            
            linked = []
            
            for teacher in teachers:
                print(f"\n教师: {teacher.name}")
                print(f"  邮箱: {teacher.email}")
                
                # 查找匹配的用户
                user = None
                if teacher.email:
                    user = User.query.filter_by(email=teacher.email).first()
                
                if user:
                    print(f"  找到匹配用户: {user.username} (ID: {user.id})")
                    
                    # 检查用户是否已关联其他教师
                    if user.teacher_profile:
                        print(f"  ⚠ 用户已关联到教师: {user.teacher_profile.name}")
                        continue
                    
                    # 关联
                    teacher.user_id = user.id
                    
                    # 更新用户角色为teacher
                    if user.role != 'teacher':
                        print(f"  更新用户角色: {user.role} -> teacher")
                        user.role = 'teacher'
                    
                    db.session.commit()
                    
                    linked.append({
                        'teacher_id': teacher.id,
                        'teacher_name': teacher.name,
                        'user_id': user.id,
                        'username': user.username,
                        'email': user.email
                    })
                    
                    print(f"  ✓ 已关联")
                else:
                    print(f"  ✗ 未找到匹配的用户账户")
            
            return linked
            
        except Exception as e:
            db.session.rollback()
            print(f"✗ 错误: {e}")
            import traceback
            traceback.print_exc()
            return []


def verify_links():
    """验证关联"""
    print("\n" + "="*60)
    print("验证关联结果")
    print("="*60)
    
    with app.app_context():
        try:
            # 统计
            all_teachers = Teacher.query.all()
            linked_teachers = Teacher.query.filter(Teacher.user_id.isnot(None)).all()
            unlinked_teachers = Teacher.query.filter(Teacher.user_id.is_(None)).all()
            teacher_users = User.query.filter_by(role='teacher').all()
            
            print(f"\n总教师数: {len(all_teachers)}")
            print(f"已关联用户的教师: {len(linked_teachers)}")
            print(f"未关联用户的教师: {len(unlinked_teachers)}")
            print(f"教师角色用户数: {len(teacher_users)}")
            
            if linked_teachers:
                print("\n已关联的教师:")
                for teacher in linked_teachers:
                    user = User.query.get(teacher.user_id)
                    if user:
                        print(f"  • {teacher.name} -> {user.username} ({user.email})")
            
            if unlinked_teachers:
                print("\n未关联的教师:")
                for teacher in unlinked_teachers:
                    print(f"  • {teacher.name} ({teacher.email})")
            
            return True
            
        except Exception as e:
            print(f"✗ 验证失败: {e}")
            return False


def main():
    """主函数"""
    print("\n" + "="*60)
    print("关联现有账户脚本")
    print("="*60)
    print(f"环境: {env}")
    
    # 关联账户
    linked = find_and_link_accounts()
    
    if linked:
        print(f"\n✓ 成功关联 {len(linked)} 个账户")
        
        print("\n关联详情:")
        for item in linked:
            print(f"  • 教师: {item['teacher_name']}")
            print(f"    用户: {item['username']} ({item['email']})")
    else:
        print("\n没有关联任何账户")
    
    # 验证
    verify_links()
    
    print("\n" + "="*60)
    print("✓ 完成")
    print("="*60)
    
    return True


if __name__ == '__main__':
    try:
        success = main()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n✗ 发生错误: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
